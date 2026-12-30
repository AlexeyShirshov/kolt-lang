#!/usr/bin/env python3
"""Build run_step52.py from accepted step49 runner (transform + splices)."""
import hashlib, os, shutil
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step52"
src49 = open(WT + "/.pdca/issue-104-105/rv1/step49/run_step49.py", encoding="utf-8").read()
src = src49

def must(old, new, cnt=1):
    global src
    assert src.count(old) >= cnt, old[:200]
    src = src.replace(old, new, cnt)

# docstring
i0 = src.index('"""'); i1 = src.index('"""', i0 + 3) + 3
src = src[:i0] + '''"""Step 52 runner: compile the eligible identity sample with the Step 52
successor compiler (eligibility rule 105-S4 unchanged + separate-channel
outcome ABI on both boundaries), build fixture/host/inspector, inspect
executed metadata/IL, then run one synchronous mixed call per fresh process:
  - registered seed 7: ordinary success (payload 22, outcome 0);
  - registered seed -2147483648: fixture wraps to payload -2147483647
    (former fault sentinel) delivered as successful data at BOTH the
    callback->native and native->caller boundaries with outcome 0;
  - registered seed -715827883: fixture payload -2147483648 (former
    missing sentinel) delivered as successful data at both boundaries;
  - registered seed 13: controlled InvalidOperationException -> adapter
    outcome 1, exactly one generated fault refusal after native return;
  - missing seeds 7 and -715827883: NO delegate/GCHandle/setter in host;
    generated stub returns outcome 2 before any call, caller throws exactly
    one generated missing refusal; the would-be extreme payload is NOT
    delivered in the missing control.
Pinned LLVM 14 absolute paths, recorded LD_LIBRARY_PATH.
Exit 0 iff all required outcomes match."""''' + src[i1:]

must('STEP = WT + "/.pdca/issue-104-105/rv1/step49"',
     'STEP = WT + "/.pdca/issue-104-105/rv1/step52"')
must('COMPILER = STEP + "/compiler/kolt_missing_native.py"',
     'COMPILER = STEP + "/compiler/kolt_outcome_native.py"')
must('CAPREPORT = BUILD + "/missing-capability.json"',
     'CAPREPORT = BUILD + "/outcome-capability.json"')
must('GENERATED_DLL = BUILD + "/generated-out/MissingGenerated.dll"',
     'GENERATED_DLL = BUILD + "/generated-out/OutcomeGenerated.dll"')
must('HOST_EXE = BUILD + "/host-out/MissingHost"\nHOST_DLL = BUILD + "/host-out/MissingHost.dll"',
     'HOST_EXE = BUILD + "/host-out/OutcomeHost"\nHOST_DLL = BUILD + "/host-out/OutcomeHost.dll"')
must('INSPECTOR_EXE = BUILD + "/inspector-out/Step49Inspector"',
     'INSPECTOR_EXE = BUILD + "/inspector-out/Step52Inspector"')
must('LIB = BUILD + "/libmissing.so"', 'LIB = BUILD + "/liboutcome.so"')
must('ABI_FAULT = -2147483647\nABI_MISSING = -2147483648',
     'OUTCOME_SUCCESS = 0\nOUTCOME_CALLBACK_FAULT = 1\nOUTCOME_MISSING_CALLBACK = 2\n\ndef wrap32(x):\n    return ((x + (1 << 31)) % (1 << 32)) - (1 << 31)')

# env-tool-identity notes
must('fh.write("note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts; "',
     'fh.write("note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts (csharp, FTS-only, no usable production symbols); "')
src = src.replace('Step49Inspector (System.Reflection.Metadata + reflection IL ', 'Step52Inspector (System.Reflection.Metadata + reflection IL ')
must('"new isolated prototype C# is not in the production index, so prototype symbol facts are "\n             "established semantically by the Step52Inspector (System.Reflection.Metadata + reflection IL "\n             "tokens), not by text search alone\\n")',
     '"new isolated prototype C# is not in the production index, so prototype symbol facts are "\n             "established semantically by the Step52Inspector (System.Reflection.Metadata + reflection IL "\n             "tokens), not by text search alone\\n")')
must('fh.write("note: Context7 /dotnet/runtime consulted before code for Marshal.GetFunctionPointerForDelegate, "\n             "GCHandle.Alloc/Free rooting and GC.KeepAlive semantics (no new APIs beyond accepted Steps 40/47/48)\\n")',
     'fh.write("note: Context7 /dotnet/runtime consulted before code for reverse P/Invoke / Marshal.GetFunctionPointerForDelegate with a blittable delegate carrying an out int payload parameter (outcome code returned in-band as separate channel); GCHandle.Alloc/Free rooting and GC.KeepAlive as in accepted Steps 40/47/49\\n")')

# PINS block
pa = src.index("PINS = {"); pb = src.index("\n}\n", pa) + 3
new_pins = '''PINS = {
    "plan-step52-boundary.md": "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890" "006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step51/observation-step51.md": "54f51ea5bf67bc0e13118fbde46c7ebb1db5a3b3569359d30b47e70bd4b768e4",
    "step49/observation-step49.md": "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed",
    "step49/compiler/kolt_missing_native.py": "ea2200b40226e253bbd19dd0943bb4010813e00057c50631782184075683f66a",
    "step49/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
    "step48/observation-step48.md": "993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108",
    "step48/compiler/kolt_eligibility_native.py": "a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6",
    "step40/observation-step40.md": "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step46/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
    "step46/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
}
'''
# fix scout-105 pin split accidentally: make exact
new_pins = new_pins.replace('"9890" "006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"',
                            '"9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54"')
src = src[:pa] + new_pins + src[pb:]

# original sample identity block -> step52 identity sample block
sa = src.index('same = sha(SAMPLES + "/mixedsync.kolt")')
sb = src.index('\n\n\ndef dotnet_build', sa)
new_block = '''step52_sample = SAMPLES + "/outcomesync.kolt"
with open(os.path.join(LOGS, "step52-sample-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step52 sample identity recorded_utc={now()}\\n")
    fh.write(f"step52/samples/outcomesync.kolt sha256={sha(step52_sample)}\\n")
    fh.write(f"step49/samples/mixedsync.kolt sha256={PINS['step49/samples/mixedsync.kolt']}\\n")
    fh.write("note: Step 52 sample differs from Step 40/49 sample only in the kernel return: 'return mid' (identity) instead of 'return mid*2+5', so the former sentinel payload values reach the final boundary untransformed; the adapter statement, regions and managed forwarding are identical\\n")
    fh.write(f"contains_identity_return={'return mid' in open(step52_sample, encoding='utf-8').read()}\\n")'''
src = src[:sa] + new_block + src[sb:]

# remaining sample path renames
src = src.replace('"/mixedsync.kolt"', '"/outcomesync.kolt"')
src = src.replace("'/mixedsync.kolt'", "'/outcomesync.kolt'")

must('fh.write(f"# step49 eligibility/binding probes recorded_utc={now()}\\n")',
     'fh.write(f"# step52 eligibility/binding probes recorded_utc={now()}\\n")')

# compile section renames
for old, new in [
    ('LL = BUILD + "/missing.ll"', 'LL = BUILD + "/outcome.ll"'),
    ('OBJ = BUILD + "/missing.o"', 'OBJ = BUILD + "/outcome.o"'),
    ('"compile-mixedsync.log"', '"compile-outcomesync.log"'),
    ('failures.append("compile-mixedsync")', 'failures.append("compile-outcomesync")'),
    ('GEN_CSPROJ = MANAGED_OUT + "/MissingGenerated.csproj"', 'GEN_CSPROJ = MANAGED_OUT + "/OutcomeGenerated.csproj"'),
    ('MissingGenerated.csproj sha256=', 'OutcomeGenerated.csproj sha256='),
    ('fh.write("--- MissingGenerated.csproj ---\\n"', 'fh.write("--- OutcomeGenerated.csproj ---\\n"'),
    ('"opt-verify-missing.log"', '"opt-verify-outcome.log"'),
    ('"llc-missing.log"', '"llc-outcome.log"'),
    ('"nm-missing.log"', '"nm-outcome.log"'),
    ('"objdump-missing.log"', '"objdump-outcome.log"'),
    ('"gcc-link-missing.log"', '"gcc-link-outcome.log"'),
    ('"nm-lib-missing.log"', '"nm-lib-outcome.log"'),
    ('"objdump-lib-missing.log"', '"objdump-lib-outcome.log"'),
    ('shutil.copyfile(LIB, BUILD + "/host-out/libmissing.so")', 'shutil.copyfile(LIB, BUILD + "/host-out/liboutcome.so")'),
    ('shutil.copyfile(LIB, BUILD + "/generated-out/libmissing.so")', 'shutil.copyfile(LIB, BUILD + "/generated-out/liboutcome.so")'),
    ('print(f"copied libmissing.so to host-out/generated-out sha256={sha(LIB)}")', 'print(f"copied liboutcome.so to host-out/generated-out sha256={sha(LIB)}")'),
    ('STEP + "/host/MissingHost.csproj"', 'STEP + "/host/OutcomeHost.csproj"'),
]:
    must(old, new)

src = src.replace('MissingGenerated.ManagedCaller.managedCaller', 'OutcomeGenerated.ManagedCaller.managedCaller')
src = src.replace('Step49Inspector.csproj', 'Step52Inspector.csproj')
must('    if rc != 0 or "Method=managedCaller" not in out or "Method=ContainedAdjust" not in out \\\n            or "MixedFaultException" not in out or "MixedMissingCallbackException" not in out \\\n            or "PinvokeImpl" not in out:',
     '    if rc != 0 or "Method=managedCaller" not in out or "Method=ContainedAdjust" not in out \\\n            or "MixedFaultException" not in out or "MixedMissingCallbackException" not in out \\\n            or "AbiOutcome" not in out or "PinvokeImpl" not in out:')

# splice check functions
def splice(start_marker, end_marker, txtfile):
    global src
    a = src.index(start_marker)
    b = src.index(end_marker, a)
    new = open(os.path.join(STEP, txtfile), encoding="utf-8").read().rstrip() + "\n"
    src = src[:a] + new + src[b:]

splice("def check_success_run(out, seed):", "\ndef check_fault_run(out):", "check_success52.txt")
splice("def check_fault_run(out):", "\ndef check_missing_run(out, seed):", "check_fault52.txt")
splice("def check_missing_run(out, seed):", "\nsummary = []", "check_missing52.txt")

# splice runs execution
a = src.index("summary = []\n")
b = src.index('with open(os.path.join(LOGS, "missing-summary.log")', a)
runs_new = open(os.path.join(STEP, "runs52.txt"), encoding="utf-8").read().rstrip() + "\n\n"
src = src[:a] + runs_new + src[b:]

# summary log renames
src = src.replace('"missing-summary.log"', '"outcome-summary.log"')
src = src.replace('# step49 missing/registered/fault summary', '# step52 outcome/registered/fault summary')
src = src.replace('libmissing_sha256=', 'liboutcome_sha256=')
src = src.replace('missing_o_sha256=', 'outcome_o_sha256=')
src = src.replace('missing_ll_sha256=', 'outcome_ll_sha256=')

out = os.path.join(STEP, "run_step52.py")
open(out, "w", encoding="utf-8", newline="\n").write(src)
print("wrote", out, os.path.getsize(out))
for bad in ["MissingGenerated", "libmissing", "MissingHost", "missing-capability", "compile-mixedsync"]:
    print(bad, src.count(bad))
print("step49 mentions:", src.count("step49"), "Step 49 mentions:", src.count("Step 49"))
