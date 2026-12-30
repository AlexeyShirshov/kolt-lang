#!/usr/bin/env python3
"""Step 58 transform: build successor sources/runner/compat from accepted
Step 57 sources by asserted replacements. Step 57 files are only read.
Changes inside the contract only: fixture throws BOTH ordinary types on
one build (FormatException seed 29, InvalidOperationException seed 30);
generated adapter replaces the narrow type catch with ONE common
catch (System.Exception) handler naming no fixture type; separate
outcome channel unchanged (fault=1)."""
import os, re, shutil, py_compile
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
RV1 = WT + "/.pdca/issue-104-105/rv1"
S57 = RV1 + "/step57"
S58 = RV1 + "/step58"
for d in ["samples", "compiler", "bridge", "fixture", "host", "inspector"]:
    os.makedirs(os.path.join(S58, d), exist_ok=True)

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
shutil.copyfile(S57 + "/bridge/bridge.c", S58 + "/bridge/bridge.c")

# ---- samples: main byte-identical to step57 otherfaultsync; probes identical ----
shutil.copyfile(S57 + "/samples/otherfaultsync.kolt", S58 + "/samples/unifiedfaultsync.kolt")
for fn in ["r-adjust-nested.kolt", "r-await.kolt", "r-managed-adjust.kolt", "r-stringtype.kolt",
           "r-unannotated.kolt", "r-unknown-call.kolt", "rejected-triple.kolt"]:
    shutil.copyfile(S57 + "/samples/" + fn, S58 + "/samples/" + fn)

# ---- fixture: both ordinary exception types on one build ----
fix = rd(S57 + "/fixture/SyncProbe.cs")
fix = rep(fix, "Step 57 managed environment fixture (successor of the Step 52 fixture; not the Kolt kernel path).",
          "Step 58 managed environment fixture (successor of the Step 57 fixture; not the Kolt kernel path).", 1, "fix-head")
fix = rep(fix, """    ///     wrap, as in Steps 40/47/49/52), except for FaultSeed (29) where
    ///     the body prints FIXTURE_ADJUST_THROW and actually throws a
    ///     controlled FormatException -- an ordinary application exception outside the
    ///     InvalidOperationException type checked in Steps 47/52 (the generated
    ///     adapter catches ONLY FormatException and reports fault outcome 1 on the
    ///     separate outcome channel before returning through the C ABI). The wrap is""",
          """    ///     wrap, as in Steps 40/47/49/52/57), except for two fault seeds where
    ///     the body prints FIXTURE_ADJUST_THROW and actually throws a
    ///     controlled ordinary application exception: FormatFaultSeed (29)
    ///     throws FormatException, InvalidOperationFaultSeed (30) throws
    ///     InvalidOperationException -- both on the SAME build. The generated
    ///     adapter has ONE common handler (catch System.Exception) and
    ///     converts either escape to fault outcome 1 on the separate outcome
    ///     channel before returning through the C ABI, without matching
    ///     either fixture type name. The wrap is""", 1, "fix-seeddoc")
fix = rep(fix, """        public const int FaultSeed = 29;
        public const string FaultMessage = "controlled-other-fault-step57";""",
          """        public const int FormatFaultSeed = 29;
        public const string FormatFaultMessage = "controlled-unified-fault-step58-format";
        public const int InvalidOperationFaultSeed = 30;
        public const string InvalidOperationFaultMessage = "controlled-unified-fault-step58-invalidoperation";""", 1, "fix-consts")
old_throw = """            if (value == FaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(FormatException).FullName} " +
                    $"exceptionMessage={FaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new FormatException(FaultMessage);
            }"""
new_throw = """            if (value == FormatFaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(FormatException).FullName} " +
                    $"exceptionMessage={FormatFaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new FormatException(FormatFaultMessage);
            }
            if (value == InvalidOperationFaultSeed)
            {
                Console.WriteLine(
                    $"FIXTURE_ADJUST_THROW invocation={id} arg={value} " +
                    $"exceptionType={typeof(InvalidOperationException).FullName} " +
                    $"exceptionMessage={InvalidOperationFaultMessage} " +
                    $"thread={Thread.CurrentThread.ManagedThreadId} osTid={tid}");
                Console.Out.Flush();
                throw new InvalidOperationException(InvalidOperationFaultMessage);
            }"""
fix = rep(fix, old_throw, new_throw, 1, "fix-throw")
assert "FaultSeed =" not in fix.replace("FormatFaultSeed =", "").replace("InvalidOperationFaultSeed =", "")
assert "catch (" not in fix
wr(S58 + "/fixture/SyncProbe.cs", fix)
shutil.copyfile(S57 + "/fixture/InteropProbe.csproj", S58 + "/fixture/InteropProbe.csproj")

# ---- host ----
host = rd(S57 + "/host/Program.cs")
host = host.replace("OtherFaultGenerated", "UnifiedFaultGenerated")
host = host.replace("libotherfault.so", "libunifiedfault.so")
host = host.replace("OtherFaultHost", "UnifiedFaultHost")
host = host.replace("Step 57", "Step 58")
host = rep(host, "// Step 58 loader/owner host (successor of the Step 58 host; handwritten loader\n// only, like Steps 40/47/49/52; the fault seed is SyncProbe.FaultSeed=29).",
           "// Step 58 loader/owner host (successor of the Step 57 host; handwritten loader\n// only, like Steps 40/47/49/52/57; the fault seeds are\n// SyncProbe.FormatFaultSeed=29 and SyncProbe.InvalidOperationFaultSeed=30).", 1, "host-head")
host = rep(host, "bool faultSeed = registered && seed == SyncProbe.FaultSeed;",
           "bool faultSeed = registered && (seed == SyncProbe.FormatFaultSeed || seed == SyncProbe.InvalidOperationFaultSeed);", 1, "host-faultseed")
assert "catch (FormatException" not in host and "catch (InvalidOperationException" not in host
assert "libotherfault" not in host and "OtherFaultGenerated" not in host and "SyncProbe.FaultSeed" not in host
wr(S58 + "/host/Program.cs", host)
hproj = rd(S57 + "/host/OtherFaultHost.csproj")
hproj = hproj.replace("OtherFaultGenerated", "UnifiedFaultGenerated").replace("OtherFaultHost", "UnifiedFaultHost")
wr(S58 + "/host/UnifiedFaultHost.csproj", hproj)

# ---- inspector ----
insp = rd(S57 + "/inspector/Program.cs")
insp = rep(insp, "// Step 57 inspector (read-only probe, not a compiler stage; successor of the Step 57 inspector).",
           "// Step 58 inspector (read-only probe, not a compiler stage; successor of the Step 57 inspector).", 1, "insp-head")
insp = rep(insp, "//   generated ContainedAdjust must call Body and catch\n//   FormatException only (Step 57 containment scope); the host must call",
           "//   generated ContainedAdjust must call Body and catch\n//   System.Exception (common handler, Step 58 containment rule; no fixture\n//   type-name matching); the host must call", 1, "insp-catch")
insp = insp.replace("Step57Inspector", "Step58Inspector")
assert "Step57Inspector" not in insp
wr(S58 + "/inspector/Program.cs", insp)
iproj = rd(S57 + "/inspector/Step57Inspector.csproj").replace("Step57Inspector", "Step58Inspector")
wr(S58 + "/inspector/Step58Inspector.csproj", iproj)

# ---- compiler: successor of kolt_otherfault_native.py (globals first) ----
comp = rd(S57 + "/compiler/kolt_otherfault_native.py")
comp = comp.replace("OtherFaultGenerated", "UnifiedFaultGenerated")
comp = comp.replace("libotherfault.so", "libunifiedfault.so")
comp = comp.replace("kolt_otherfault_native.py", "kolt_unifiedfault_native.py")
comp = comp.replace("check_step57_shape", "check_step58_shape")
comp = comp.replace("kolt-step57.otherfault", "kolt-step58.unifiedfault")
comp = comp.replace("Step 57", "Step 58").replace("Step57", "Step58").replace("step57", "step58")
comp = rep(comp, """(successor of the Step 58
kolt_unifiedfault_native.py; Steps 49/52 compilers preserved unchanged in
step49/ and step58/)""",
           """(successor of the Step 57
kolt_otherfault_native.py; Steps 49/52/57 compilers preserved unchanged in
step49/, step52/ and step57/)""", 1, "comp-successor")
comp = rep(comp, "OUTCOME ABI (the Step 58 change).", "OUTCOME ABI (unchanged from Step 52/57).", 1, "comp-outcome-head")
comp = rep(comp, "Step 58 separates the channels", "Steps 52/57 separate the channels", 1, "comp-outcome-sep")
comp = rep(comp, """CONTAINMENT (the Step 58 change, scope explicit): the generated adapter
catches ONLY System.FormatException -- the ordinary application exception
thrown by the Step 58 fixture body -- on the managed side of the reverse
boundary, writes dummy payload 0 and returns outcome CallbackFault=1
BEFORE returning through the C ABI. The InvalidOperationException type
checked in Steps 47/52 is neither thrown by the Step 58 fixture nor
caught here; every other exception type is outside this containment
scope and is not exercised or claimed.""",
           """CONTAINMENT (the Step 58 change, scope explicit): the generated adapter
has ONE common handler, catch (System.Exception ex), around the body
call on the managed side of the reverse boundary. ANY ordinary catchable
managed exception escaping the supported callback body is converted to
dummy payload 0 + outcome CallbackFault=1 BEFORE returning through the
C ABI. The conversion does NOT match on any fixture exception type name:
the handler names no concrete exception type and only logs the runtime
type/message of whatever was caught. The two fixture exception types
exercised on this one build (Step 58 seeds 29 and 30) are ordinary BCL
exceptions deriving from System.Exception; no other type is claimed.
Fatal process failures, other ABI paths and general CLR exception
lowering are outside this scope and are not exercised or claimed.""", 1, "comp-contain-doc")
comp, n = re.subn(r'"containedException": "System\.FormatException", "containmentScope": ".*?", "previousCheckedException": ".*?",',
                  '"containmentRule": "ONE common handler catch (System.Exception) in generated CallbackAdapter.ContainedAdjust on the managed side of the reverse boundary, before return through the C ABI; dummy payload 0 + outcome CallbackFault=1 on the separate channel; conversion does not match any fixture exception type name", '
                  '"exceptionTypesExercisedOnThisBuild": ["System.FormatException", "System.InvalidOperationException"], '
                  '"containmentScope": "ordinary catchable managed exceptions escaping the supported synchronous callback body only; fatal process failures, other ABI paths and general CLR exception lowering outside scope and not exercised or claimed",',
                  comp, count=1, flags=re.S)
assert n == 1, n
comp = rep(comp, '// try/catch (FormatException only -- Step 58 containment scope) and reports',
           '// try/catch (System.Exception -- Step 58 common handler; no fixture type-name matching) and reports', 1, "comp-catch-comment")
comp = rep(comp, """    lines.append("// Containment scope: ONLY FormatException is caught, on the")
    lines.append("// managed side, before any return through the C ABI; the")
    lines.append("// InvalidOperationException type checked in Steps 47/52 is")
    lines.append("// neither thrown by the Step 58 fixture nor caught here.")""",
           """    lines.append("// Containment scope: ONE common handler catches")
    lines.append("// System.Exception (any ordinary catchable managed exception")
    lines.append("// escaping the supported callback body), on the managed side,")
    lines.append("// before any return through the C ABI; it names no fixture type.")""", 1, "comp-scope-comment")
comp = rep(comp, "catch (FormatException ex)", "catch (Exception ex)", 1, "comp-catch")
assert "catch (FormatException" not in comp
assert "catch (InvalidOperationException" not in comp
assert "catch (Exception ex)" in comp
assert "def check_step58_shape" in comp and "check_step58_shape(funcs)" in comp
wr(S58 + "/compiler/kolt_unifiedfault_native.py", comp)

# ---- runner: transform run_step57.py (globals first) ----
run = rd(S57 + "/run_step57.py")
run = run.replace("OtherFaultGenerated", "UnifiedFaultGenerated")
run = run.replace("libotherfault", "libunifiedfault")
run = run.replace("OtherFaultHost", "UnifiedFaultHost")
run = run.replace("OtherFault", "UnifiedFault")
run = run.replace("otherfault", "unifiedfault")
run = run.replace("kolt_otherfault_native.py", "kolt_unifiedfault_native.py")
run = run.replace("Step 57", "Step 58").replace("Step57", "Step58").replace("step57", "step58")

new_fault_fn = '''def check_fault_run(out, seed, exctype, message, wouldbe):
    problems = []
    label = f"fault{seed}"
    lines = (out or "").splitlines()
    seq = [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("BRIDGE_BEGIN_CALL ", "bridge-begin"),
        ("LOADER_ENTER ", "loader-enter"),
        ("LINK1_MANAGED_CALLER_ENTER ", "link1"),
        ("NATIVE_TRACE callId=1 stage=1 ", "kernel-enter"),
        ("NATIVE_TRACE callId=1 stage=10 ", "transition-enter"),
        ("CALLBACK_ADAPTER_ENTER ", "adapter-enter"),
        ("FIXTURE_ADJUST_ENTER ", "fixture-enter"),
        ("FIXTURE_ADJUST_THROW ", "fixture-throw"),
        ("CALLBACK_ADAPTER_CATCH ", "adapter-catch"),
        ("NATIVE_TRACE callId=1 stage=12 ", "stub-fault-detected"),
        ("NATIVE_TRACE callId=1 stage=13 ", "kernel-fault-return"),
        ("LINK5_MANAGED_CALLER_ERROR_RETURN ", "link5-error-return"),
        ("CALLER_FAILURE_OBSERVED ", "caller-failure"),
        ("LOADER_FAULT_RETURN ", "loader-fault-return"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
        ("BRIDGE_END_CALL ", "bridge-end"),
        ("RESULT=", "result"),
    ]
    check_sequence(lines, seq, problems, label)
    check_absent(lines, ["FIXTURE_ADJUST_RETURN ", "CALLBACK_ADAPTER_RETURN ",
                         "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
                         "NATIVE_TRACE callId=1 stage=3 ", "NATIVE_TRACE callId=1 stage=14 ",
                         "NATIVE_TRACE callId=1 stage=15 ",
                         "LINK5_MANAGED_CALLER_RETURN ", "LINK5_MANAGED_CALLER_MISSING_RETURN ",
                         "LOADER_RETURN ", "MISSING_CALLBACK_OBSERVED ", "CALLBACK_NOT_REGISTERED "],
                 problems, label)
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"{label}: CHECK_FAIL/Unhandled marker present")
    other_type = "System.InvalidOperationException" if seed == 29 else "System.FormatException"
    other_msg = "controlled-unified-fault-step58-invalidoperation" if seed == 29 else "controlled-unified-fault-step58-format"
    if other_type in (out or "") or other_msg in (out or ""):
        problems.append(f"{label}: the OTHER fixture exception type/message present in this target run (not the same unified build entry)")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    checks = [
        (val("NATIVE_TRACE callId=1 stage=1 ", "value"), str(seed), "kernel-enter value"),
        (val("NATIVE_TRACE callId=1 stage=10 ", "value"), str(seed), "transition-enter value"),
        (val("CALLBACK_ADAPTER_ENTER ", "invocation"), "1", "adapter invocation"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), str(seed), "adapter arg"),
        (val("FIXTURE_ADJUST_ENTER ", "invocation"), "1", "fixture invocation"),
        (val("FIXTURE_ADJUST_ENTER ", "arg"), str(seed), "fixture arg"),
        (val("FIXTURE_ADJUST_THROW ", "invocation"), "1", "throw invocation"),
        (val("FIXTURE_ADJUST_THROW ", "arg"), str(seed), "throw arg"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionMessage"), message, "throw message"),
        (val("FIXTURE_ADJUST_THROW ", "exceptionType"), exctype, "throw exceptionType"),
        (val("CALLBACK_ADAPTER_CATCH ", "invocation"), "1", "catch invocation"),
        (val("CALLBACK_ADAPTER_CATCH ", "arg"), str(seed), "catch arg"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionMessage"), message, "catch message"),
        (val("CALLBACK_ADAPTER_CATCH ", "exceptionType"), exctype, "catch exceptionType (= thrown type, same call)"),
        (val("CALLBACK_ADAPTER_CATCH ", "outcome"), "1", "catch outcome fault (separate channel)"),
        (val("CALLBACK_ADAPTER_CATCH ", "payload"), "0", "catch dummy payload"),
        (val("NATIVE_TRACE callId=1 stage=12 ", "value"), "0", "stub fault dummy payload"),
        (val("NATIVE_TRACE callId=1 stage=13 ", "value"), "0", "kernel fault dummy payload"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "outcome"), "1", "link5 outcome fault"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "payload"), "0", "link5 dummy payload"),
        (val("LINK5_MANAGED_CALLER_ERROR_RETURN ", "nativeReturned"), "true", "nativeReturned"),
        (val("CALLER_FAILURE_OBSERVED ", "count"), "1", "caller failure count"),
        (val("CALLER_FAILURE_OBSERVED ", "exceptionType"), "UnifiedFaultGenerated.MixedFaultException", "caller exception type"),
        (val("CALLER_FAILURE_OBSERVED ", "outcome"), "1", "caller outcome"),
        (val("CALLER_FAILURE_OBSERVED ", "code"), "1", "caller code"),
        (val("CALLER_FAILURE_OBSERVED ", "afterNativeReturn"), "true", "caller afterNativeReturn"),
        (val("LOADER_FAULT_RETURN ", "seed"), str(seed), "loader seed"),
        (val("LOADER_FAULT_RETURN ", "outcome"), "1", "loader outcome"),
        (val("LOADER_FAULT_RETURN ", "successResultWouldBe"), str(wouldbe), "would-be success result"),
        (val("LOADER_FAULT_RETURN ", "notDelivered"), "true", "notDelivered"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"{label}: {lab}={got} expected={want}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=FAULT_CONTAINED "):
        problems.append(f"{label}: RESULT not FAULT_CONTAINED: {result_line[:200]}")
    for key, want in [("seed", str(seed)), ("outcome", "1"), ("payload", "0"), ("result", "0"), ("successResultWouldBe", str(wouldbe)),
                      ("adapterInvocations", "1"), ("fixtureAdjustInvocations", "1"),
                      ("fixtureTripleInvocations", "0"), ("missingObservations", "0"),
                      ("faultObservations", "1"), ("traceCalls", "4"),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"{label}: RESULT {key}={fld(result_line, key)} expected={want}")
    check_single_thread(lines, [p for p, _l in seq], problems, label)
    check_registered_handle_history(lines, problems, label)
    return problems
'''
run, n = re.subn(r"def check_fault_run\(out\):.*?(?=\n\ndef check_missing_run)", lambda m: new_fault_fn.rstrip("\n"), run, count=1, flags=re.S)
assert n == 1, n

new_doc = '''"""Step 58 runner: successor of the accepted Step 57 runner on the same
separate-channel outcome ABI (codes 0/1/2, payload via out-parameters).
Compile the eligible identity sample ONCE with the Step 58 successor
compiler (eligibility 105-S4 unchanged; generated adapter has ONE common
catch (System.Exception) containment handler naming no fixture type),
build fixture/host/inspector once, inspect executed metadata/IL, then
run one synchronous mixed call per fresh process against that SAME build:
  - registered seed 7: ordinary success (payload 22, outcome 0);
  - registered seed -2147483648: payload -2147483647 as successful data
    at both boundaries with outcome 0 (success path preserved);
  - registered seed 29 TARGET A: fixture body actually entered through
    reverse P/Invoke throws System.FormatException
    (controlled-unified-fault-step58-format); the common generated
    handler converts it on the managed side to outcome 1 with dummy
    payload 0 BEFORE returning through the C ABI; native stages 12/13
    propagate code 1 (no success stages 11/2/3); generated caller throws
    exactly one MixedFaultException after native return; would-be 88
    not delivered;
  - registered seed 30 TARGET B: same build/host/lib, fixture throws
    System.InvalidOperationException
    (controlled-unified-fault-step58-invalidoperation); the SAME common
    handler converts it identically; would-be 91 not delivered;
  - missing seed 7 control: outcome 2, distinct from outcome 1.
Pinned LLVM 14 absolute paths, recorded LD_LIBRARY_PATH.
Exit 0 iff all required outcomes match."""'''
run, n = re.subn(r'"""Step 58 runner:.*?"""', lambda m: new_doc, run, count=1, flags=re.S)
assert n == 1, n

new_pins = '''PINS = {
    "plan-step58-boundary.md": "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step57/observation-step57.md": "e761db691e00d55515c8d165bb5b03d3eaf9c7f377c019918c72a3218d83f60f",
    "step57/compiler/kolt_otherfault_native.py": "c3705060ab8f1d18b5019f8555b229abe8527cd2449b9d169633709bb3510ce2",
    "step57/fixture/SyncProbe.cs": "b324fca2c84beddf2da6610c0afdfcacff0e5013945b1c8199a86fd00c4224bb",
    "step57/host/Program.cs": "6e21f10fc551115f12ab41835fda5629b1c0f1e0b8514570319279a15f937fe6",
    "step57/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
    "step57/samples/otherfaultsync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
    "step56/observation-step56.md": "16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a",
    "step52/observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
    "step52/compiler/kolt_outcome_native.py": "ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
}
'''
run, n = re.subn(r"PINS = \{.*?\n\}\n", lambda m: new_pins, run, count=1, flags=re.S)
assert n == 1, n

new_sample_block = '''step58_sample = SAMPLES + "/unifiedfaultsync.kolt"
with open(os.path.join(LOGS, "step58-sample-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step58 sample identity recorded_utc={now()}\\n")
    fh.write(f"samples/unifiedfaultsync.kolt sha256={sha(step58_sample)}\\n")
    fh.write(f"step57/samples/otherfaultsync.kolt sha256={PINS['step57/samples/otherfaultsync.kolt']}\\n")
    fh.write(f"step58 sample byte-identical to step57 otherfaultsync sample: {open(step58_sample,'rb').read() == open(RV1 + '/step57/samples/otherfaultsync.kolt','rb').read()}\\n")
    fh.write("note: identity kernel 'return mid', adapter statement/regions/forwarding unchanged; Step 58 changes the fixture to throw both exercised types on one build and the generated adapter to one common catch (System.Exception) handler naming no fixture type\\n")
    fh.write(f"contains_identity_return={'return mid' in open(step58_sample, encoding='utf-8').read()}\\n")
'''
run, n = re.subn(r"step58_sample = SAMPLES \+ \"/unifiedfaultsync\.kolt\"\nwith open\(os\.path\.join\(LOGS, \"step58-sample-identity\.log\"\).*?contains_identity_return.*?\n",
                 lambda m: new_sample_block, run, count=1, flags=re.S)
assert n == 1, n

run = rep(run, "(separate outcome channel; Step 58 generated adapter catches FormatException before any return through the C ABI); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49/52",
          "(separate outcome channel; Step 58 generated adapter has one common catch (System.Exception) containment handler naming no fixture type, converting both exercised fixture exceptions on the same build before any return through the C ABI); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49/52/57", 1, "run-context7-note")
run = rep(run, "outcome 2 (missing) is distinct from outcome 1 (other-fault) on the same separate channel",
          "outcome 2 (missing) is distinct from outcome 1 (unified-fault) on the same separate channel", 1, "run-missing-note")

new_fault_calls = '''    for seed, exctype, message, wouldbe, logname, tag in [
        (29, "System.FormatException", "controlled-unified-fault-step58-format", 88,
         "run-registered-seed29-unified-fault-format.log", "registered-seed29-unified-fault-format"),
        (30, "System.InvalidOperationException", "controlled-unified-fault-step58-invalidoperation", 91,
         "run-registered-seed30-unified-fault-invalidoperation.log", "registered-seed30-unified-fault-invalidoperation"),
    ]:
        rc, out, err = run([HOST_EXE, "registered", str(seed)], logname,
                           timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"step58 unified containment TARGET on the SAME single build as the other fault seed: seed={seed} -> fixture throws {exctype} {message} -> the one generated adapter common handler catch (System.Exception) converts it (managed side only, before returning through the C ABI, no fixture type-name matching) to outcome=1 payload dummy 0 -> stub stage12/kernel stage13 propagate code 1 without success continuation -> exactly one UnifiedFaultGenerated.MixedFaultException after native return; would-be {wouldbe} not delivered; no unwinding through C ABI")
        problems = check_fault_run(out, seed, exctype, message, wouldbe)
        result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
        ok = (rc == 0 and result_line.startswith("RESULT=FAULT_CONTAINED ") and err == "" and not problems)
        summary.append((tag, rc, result_line, ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:12]:
                print(f"  fault{seed} problem: {p}")
'''
run, n = re.subn(r'    rc, out, err = run\(\[HOST_EXE, "registered", "29"\], "run-registered-seed29-unifiedfault\.log".*?print\(f"  fault problem: \{p\}"\)\n',
                 lambda m: new_fault_calls, run, count=1, flags=re.S)
assert n == 1, n

old_libline = '''    fh.write(f"libunifiedfault_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\\n")'''
assert run.count(old_libline) == 1, run.count(old_libline)
run = run.replace(old_libline, old_libline + '''
    fh.write(f"host_exe_sha256={sha(HOST_EXE) if os.path.isfile(HOST_EXE) else 'MISSING'}\\n")
    fh.write("same_build_single_compile=true fault_seeds=29(System.FormatException),30(System.InvalidOperationException) common_handler=catch(System.Exception)\\n")''', 1)
assert "UnifiedFaultGenerated" in run and "libunifiedfault" in run and "kolt_unifiedfault_native.py" in run
assert "OtherFaultGenerated" not in run and "libotherfault" not in run
assert 'run([HOST_EXE, "registered", "29"]' not in run
wr(S58 + "/run_step58.py", run)
py_compile.compile(S58 + "/run_step58.py", doraise=True)
py_compile.compile(S58 + "/compiler/kolt_unifiedfault_native.py", doraise=True)

# ---- compat collector ----
compat = rd(S57 + "/collect_compat57.py")
compat = compat.replace("step57", "step58").replace("Step 57", "Step 58").replace("Step57", "Step58")
wr(S58 + "/collect_compat58.py", compat)
py_compile.compile(S58 + "/collect_compat58.py", doraise=True)
print("transform58 OK: sources+runner+compat written from step57 predecessors")
