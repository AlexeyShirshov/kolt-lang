#!/usr/bin/env python3
"""Step 48 runner: apply eligibility rule 105-S4 (compiler/
kolt_eligibility_native.py) to factual Kolt inputs — the original
Step 40 sample (mixedsync.kolt, byte-identical) and a semantic variant
(variant.kolt: different native names, adapter argument expression
seed+2, added pure @native helper, different arithmetic) — build
fixture/host/inspector, inspect executed metadata/IL, then run one
synchronous mixed call per fresh process per mode/seed through the
generated ADAPTER_ROUTE stub. The rejected variant
(rejected-triple.kolt: @native using the real but unbound
SyncProbe.Triple declaration) and further probes must exit 1 with
ELIGIBILITY_REJECT (main variant) / unsupported diagnostics and no
outputs. Pinned LLVM 14 absolute paths, recorded LD_LIBRARY_PATH.
Exit 0 iff all required outcomes match."""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step48"
LOGS = STEP + "/logs"
RUNS = STEP + "/runs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_eligibility_native.py"
BRIDGE = STEP + "/bridge/bridge.c"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_NM = LLVM_BIN + "/llvm-nm"
LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
MANAGED_OUT = BUILD + "/generated"
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
GENERATED_DLL = BUILD + "/generated-out/EligibilityGenerated.dll"
HOST_EXE = BUILD + "/host-out/EligibilityHost"
HOST_DLL = BUILD + "/host-out/EligibilityHost.dll"
INSPECTOR_EXE = BUILD + "/inspector-out/Step48Inspector"
LIB = BUILD + "/libeligibility.so"
RV1 = WT + "/.pdca/issue-104-105/rv1"

os.makedirs(LOGS, exist_ok=True)
os.makedirs(RUNS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_HOST = dict(ENV_DOTNET)
ENV_HOST["LD_LIBRARY_PATH"] = (BUILD + ":" + BUILD + "/host-out:"
                               + BUILD + "/generated-out:" + LD_PATH)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(argv, logname, cwd=WT, timeout=180, env=None, extra="", subsir=None):
    log = os.path.join(subsir or LOGS, logname)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        eout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        eerr = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        rc, out, err = 124, eout, eerr + "\nTIMEOUT\n"
    end = now()
    with open(log, "w", encoding="utf-8") as fh:
        fh.write(f"# run {logname}\nrecorded_utc_start={start}\nrecorded_utc_end={end}\n")
        fh.write(f"cwd={cwd}\nargv={argv!r}\n")
        if env is not None and "LD_LIBRARY_PATH" in env:
            fh.write(f"env_LD_LIBRARY_PATH={env['LD_LIBRARY_PATH']}\n")
        if extra:
            fh.write(extra if extra.endswith("\n") else extra + "\n")
        fh.write(f"exit={rc}\n--- stdout ---\n{out}")
        if not out.endswith("\n"):
            fh.write("\n")
        fh.write(f"--- stderr ---\n{err}")
        if err and not err.endswith("\n"):
            fh.write("\n")
    print(f"{logname}: exit={rc}")
    return rc, out, err


failures = []

for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-status.log", ["git", "status", "--porcelain", "--untracked-files=all"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-dotnet-info.log", [DOTNET, "--info"], ENV_DOTNET),
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_BIN + "/llvm-config", "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
    ("env-cpu.log", ["bash", "-c", "grep -m1 'model name' /proc/cpuinfo; nproc; uname -a"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

with open(os.path.join(LOGS, "env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_BIN + "/llvm-config"),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted tools need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")
    fh.write(f"code-graph-mcp CLI on PATH: {shutil.which('code-graph-mcp')}\n")
    fh.write("note: codegraph consulted first via MCP semantic search for reverse-P/Invoke C# concepts; "
             "new isolated prototype C# is not in the production index, so prototype symbol facts are "
             "established semantically by the Step48Inspector (System.Reflection.Metadata + reflection IL "
             "tokens), not by text search alone\n")
    fh.write("note: Context7 /dotnet/runtime consulted before code for Marshal.GetFunctionPointerForDelegate, "
             "GCHandle.Alloc/Free rooting and GC.KeepAlive semantics (no new APIs beyond accepted Steps 40/47)\n")

PINS = {
    "plan-step48-boundary.md": "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
    "step40/observation-step40.md": "18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
    "step40/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
    "step40/compiler/kolt_mixed_native2.py": "96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
    "step46/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
    "step46/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
    "step47/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
    "step47/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
    "step47/samples/faultsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
}
with open(os.path.join(LOGS, "accepted-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# accepted-artifact pins recorded_utc={now()}\n")
    for rel, want in PINS.items():
        p = os.path.join(RV1, rel)
        got = sha(p) if os.path.isfile(p) else "MISSING"
        ok = got == want
        fh.write(f"{rel} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"pin-{rel}")
# step48 original sample must be byte-identical to the step40 sample
same = sha(SAMPLES + "/mixedsync.kolt") == PINS["step40/samples/mixedsync.kolt"]
with open(os.path.join(LOGS, "original-sample-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# original sample identity recorded_utc={now()}\n")
    fh.write(f"step48/samples/mixedsync.kolt sha256={sha(SAMPLES + '/mixedsync.kolt')}\n")
    fh.write(f"step40/samples/mixedsync.kolt sha256={PINS['step40/samples/mixedsync.kolt']}\n")
    fh.write(f"byte_identical={same}\n")
if not same:
    failures.append("original-sample-identity")


def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)
    return rc


if dotnet_build(STEP + "/fixture/InteropProbe.csproj",
                BUILD + "/fixture-out", "build-fixture.log") != 0 \
        or not os.path.isfile(FIXTURE_DLL):
    failures.append("build-fixture")
if dotnet_build(STEP + "/inspector/Step48Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0 \
        or not os.path.isfile(INSPECTOR_EXE):
    failures.append("build-inspector")

descriptor = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL, "metadata"],
                     "metadata-inspector-fixture.log", timeout=120, env=ENV_DOTNET)
    if rc != 0 or "Method=Adjust" not in out or "Method=Triple" not in out:
        failures.append("inspect-fixture")
    blob_m = re.search(r"Method=\S*Adjust\b[^\n]*SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    params_m = re.search(r"Method=Adjust\b[^\n]*ParamCount=(\d+)", out or "")
    blob = blob_m.group(1).lower() if blob_m else None
    descriptor = {
        "assemblyName": "InteropProbe",
        "type": "InteropProbe.SyncProbe",
        "method": "Adjust",
        "isStatic": True,
        "genericParameterCount": 0,
        "parameterCount": int(params_m.group(1)) if params_m else None,
        "signatureBlobHex": blob,
    }
    with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
        json.dump(descriptor, fh, indent=2, sort_keys=True)
        fh.write("\n")
    tampered = dict(descriptor)
    if blob:
        tampered["signatureBlobHex"] = blob[:-2] + "09"
    with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
        json.dump(tampered, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"metadata-descriptor.json blob={blob} params={descriptor['parameterCount']}")
    if blob != "00010808" or descriptor["parameterCount"] != 1:
        failures.append("fixture-Adjust-binding-mismatch")
else:
    failures.append("inspect-inputs-missing")

# probes: (tag, source, metadata-or-None, expected stderr markers, forbid markers)
probe_cases = [
    ("rejected-triple", SAMPLES + "/rejected-triple.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "operation=SyncProbe.Triple", "reason=no-applicable-adapter"],
     ["unsupported syntax"]),
    ("r-stringtype", SAMPLES + "/r-stringtype.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=non-Int-type-not-native-eligible"], []),
    ("r-unannotated", SAMPLES + "/r-unannotated.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=missing-or-unknown-region-marking"], []),
    ("r-managed-adjust", SAMPLES + "/r-managed-adjust.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=managed-region-adapter-call-forbidden"], []),
    ("r-adjust-nested", SAMPLES + "/r-adjust-nested.kolt", DESCRIPTOR,
     ["ELIGIBILITY_REJECT", "reason=adapter-route-shape-not-whole-val"], []),
    ("r-unknown-call", SAMPLES + "/r-unknown-call.kolt", DESCRIPTOR,
     ["unsupported"], []),
    ("r-await", SAMPLES + "/r-await.kolt", DESCRIPTOR,
     ["unsupported"], []),
    ("tampered-descriptor", SAMPLES + "/mixedsync.kolt",
     BUILD + "/metadata-descriptor-TAMPERED.json", ["unsupported"], []),
    ("no-descriptor", SAMPLES + "/mixedsync.kolt", None, ["unsupported"], []),
]
probe_records = []
for tag, src, meta, markers, forbids in probe_cases:
    out_ll = BUILD + f"/probe-{tag}.ll"
    probe_managed = BUILD + f"/probe-managed-{tag}"
    probe_cap = BUILD + f"/probe-{tag}-capability.json"
    for p in (out_ll, probe_cap):
        if os.path.isfile(p):
            os.remove(p)
    if os.path.isdir(probe_managed):
        shutil.rmtree(probe_managed)
    argv = ["python3", COMPILER, src, out_ll]
    if meta is not None:
        argv += ["--metadata", meta]
    argv += ["--capability-report", probe_cap, "--managed-out", probe_managed]
    rc, out, err = run(argv, f"compile-probe-{tag}.log", timeout=60)
    managed_exists = os.path.isfile(os.path.join(probe_managed, "ManagedCaller.cs"))
    markers_ok = all(m in err for m in markers) and all(m not in err for m in forbids)
    ok = (rc == 1 and markers_ok and not os.path.isfile(out_ll)
          and not os.path.isfile(probe_cap) and not managed_exists)
    probe_records.append((tag, rc, ok, os.path.isfile(out_ll), os.path.isfile(probe_cap), managed_exists))
    if not ok:
        failures.append(f"probe-{tag}")
with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step48 eligibility/binding probes recorded_utc={now()}\n")
    for tag, rc, ok, exists_after, cap_after, managed_after in probe_records:
        fh.write(f"{tag} exit={rc} ok={ok} output_exists_after={exists_after} capability_exists_after={cap_after} managed_exists_after={managed_after}\n")
    fh.write("note: rejected-triple is the main eligibility variant: same @native shape as the\n"
             "accepted samples but SyncProbe.Triple has no authorized adapter; it must reach\n"
             "ELIGIBILITY_REJECT (not parser failure) and leave no IR/capability/generated output,\n"
             "hence no executable native path. Other probes are expected-negative exit1.\n")


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def check_sequence(lines, seq, problems, label):
    idxs = []
    for prefix, lab in seq:
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            problems.append(f"{label}: {lab} count={len(hits)} expected=1")
            idxs.append(-1)
        else:
            idxs.append(hits[0])
    if any(i < 0 for i in idxs) or idxs != sorted(idxs):
        problems.append(f"{label}: event order broken idxs={idxs}")
    return idxs


def check_absent(lines, prefixes, problems, label):
    for prefix in prefixes:
        hits = [ln for ln in lines if ln.startswith(prefix)]
        if hits:
            problems.append(f"{label}: forbidden event present {prefix!r} count={len(hits)}")


def check_handle_history(lines, problems, label):
    seq = [
        ("HANDLE_ACQUIRED ", "handle-acquired"),
        ("CALLBACK_REGISTERED ", "callback-registered"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
    ]
    idxs = check_sequence(lines, seq, problems, label)
    if all(i >= 0 for i in idxs):
        acq, reg, clr, rel = idxs
        link1 = [i for i, ln in enumerate(lines) if ln.startswith("LINK1_MANAGED_CALLER_ENTER ")]
        if link1 and not (acq < link1[0] and reg < link1[0]):
            problems.append(f"{label}: handle/callback not acquired before native call")
        link5 = [i for i, ln in enumerate(lines) if ln.startswith("LINK5_MANAGED_CALLER_RETURN ")]
        result_i = [i for i, ln in enumerate(lines) if ln.startswith("RESULT=")]
        if link5 and not (clr > link5[0] and rel > link5[0]):
            problems.append(f"{label}: release not after last generated-caller return")
        if result_i and not (rel < result_i[0]):
            problems.append(f"{label}: handle not released before final RESULT (process exit)")
    for prefix, key, want in [("HANDLE_ACQUIRED ", "count", "1"),
                              ("CALLBACK_CLEARED ", "count", "1"),
                              ("HANDLE_RELEASED ", "releaseCount", "1")]:
        hits = [ln for ln in lines if ln.startswith(prefix)]
        if hits and fld(hits[0], key) != want:
            problems.append(f"{label}: {prefix.strip()} {key}={fld(hits[0], key)} expected={want}")
    rel = [ln for ln in lines if ln.startswith("HANDLE_RELEASED ")]
    if rel and fld(rel[0], "beforeExit") != "true":
        problems.append(f"{label}: HANDLE_RELEASED beforeExit != true")


def expected_for(mode, seed):
    adapter_arg = seed + 2 if mode == "variant" else seed
    mid = adapter_arg * 3 + 1
    result = (mid * 4 + 1) - 7 if mode == "variant" else mid * 2 + 5
    return adapter_arg, mid, result


def check_run(out, mode, seed):
    problems = []
    lines = (out or "").splitlines()
    adapter_arg, mid, expected = expected_for(mode, seed)
    helper_result = mid * 4 + 1 if mode == "variant" else None
    expected_traces = "7" if mode == "variant" else "5"
    label = f"{mode}-seed{seed}"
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
        ("FIXTURE_ADJUST_RETURN ", "fixture-return"),
        ("CALLBACK_ADAPTER_RETURN ", "adapter-return"),
        ("NATIVE_TRACE callId=1 stage=11 ", "transition-ok"),
        ("NATIVE_TRACE callId=1 stage=2 ", "kernel-continuation"),
        ("NATIVE_TRACE callId=1 stage=3 ", "kernel-result"),
        ("LINK5_MANAGED_CALLER_RETURN ", "link5-return"),
        ("LOADER_RETURN ", "loader-return"),
        ("CALLBACK_CLEARED ", "callback-cleared"),
        ("HANDLE_RELEASED ", "handle-released"),
        ("BRIDGE_END_CALL ", "bridge-end"),
        ("RESULT=", "result"),
    ]
    if mode == "variant":
        # scaleHelper is also @native: it emits its own stage1/stage3
        # traces around the kernel's. Core order excludes stage1/3;
        # their values/order are checked explicitly below.
        seq_core = [(p, l) for p, l in seq
                    if "stage=1 " not in p and "stage=3 " not in p]
        check_sequence(lines, seq_core, problems, label)
        s1 = [(i, fld(ln, "value")) for i, ln in enumerate(lines)
              if ln.startswith("NATIVE_TRACE callId=1 stage=1 ")]
        s3 = [(i, fld(ln, "value")) for i, ln in enumerate(lines)
              if ln.startswith("NATIVE_TRACE callId=1 stage=3 ")]
        if [v for _i, v in s1] != [str(seed), str(mid)]:
            problems.append(
                f"{label}: stage1 values={[v for _i, v in s1]} "
                f"expected=[{seed}, {mid}] (kernel-enter then helper-enter)")
        if [v for _i, v in s3] != [str(helper_result), str(expected)]:
            problems.append(
                f"{label}: stage3 values={[v for _i, v in s3]} "
                f"expected=[{helper_result}, {expected}] (helper-result then kernel-result)")
        cont = [i for i, ln in enumerate(lines)
                if ln.startswith("NATIVE_TRACE callId=1 stage=2 ")]
        if len(s1) == 2 and cont and not (s1[0][0] < cont[0] < s1[1][0]):
            problems.append(f"{label}: helper-enter not after kernel continuation")
        if len(s3) == 2 and not (s3[0][0] < s3[1][0]):
            problems.append(f"{label}: helper-result not before kernel-result")
    else:
        check_sequence(lines, seq, problems, label)
    check_absent(lines, ["FIXTURE_TRIPLE_ENTER ", "FIXTURE_TRIPLE_RETURN ",
                         "CHECK_FAIL ", "Unhandled exception"],
                 problems, label)
    for stage in ("12", "13"):
        hits = [ln for ln in lines if f"stage={stage} " in ln]
        if hits:
            problems.append(f"{label}: Step47 fault stage={stage} present (not in this step's IR)")
    if "CHECK_FAIL" in (out or "") or "Unhandled exception" in (out or ""):
        problems.append(f"{label}: CHECK_FAIL/Unhandled marker present")

    def val(prefix, key):
        hits = [ln for ln in lines if ln.startswith(prefix)]
        return fld(hits[0], key) if hits else None

    stage3_hits = [ln for ln in lines
                   if ln.startswith("NATIVE_TRACE callId=1 stage=3 ")]
    kernel_result_val = fld(stage3_hits[-1], "value") if stage3_hits else None
    checks = [
        (val("FIXTURE_ADJUST_ENTER ", "arg"), str(adapter_arg), "fixture arg"),
        (val("FIXTURE_ADJUST_RETURN ", "result"), str(mid), "fixture result"),
        (val("CALLBACK_ADAPTER_ENTER ", "arg"), str(adapter_arg), "adapter arg"),
        (val("NATIVE_TRACE callId=1 stage=2 ", "value"), str(mid), "continuation value"),
        (kernel_result_val, str(expected), "kernel result"),
        (val("LINK5_MANAGED_CALLER_RETURN ", "result"), str(expected), "link5 result"),
        (val("LOADER_RETURN ", "result"), str(expected), "loader result"),
        (val("LOADER_ENTER ", "mode"), mode, "loader mode"),
    ]
    for got, want, lab in checks:
        if got != want:
            problems.append(f"{label}: {lab}={got} expected={want}")
    result_line = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    if not result_line.startswith("RESULT=OK "):
        problems.append(f"{label}: RESULT not OK: {result_line[:160]}")
    for key, want in [("mode", mode), ("seed", str(seed)), ("result", str(expected)),
                      ("adapterArg", str(adapter_arg)), ("expectedMid", str(mid)),
                      ("adapterInvocations", "1"), ("fixtureAdjustInvocations", "1"),
                      ("fixtureTripleInvocations", "0"), ("traceCalls", expected_traces),
                      ("handleAcquired", "1"), ("handleReleased", "1"),
                      ("callbackCleared", "1"), ("failures", "0")]:
        if fld(result_line, key) != want:
            problems.append(f"{label}: RESULT {key}={fld(result_line, key)} expected={want}")
    check_handle_history(lines, problems, label)
    return problems


summary = []
MODES = [
    ("original", SAMPLES + "/mixedsync.kolt", "kernel", [7, 0]),
    ("variant", SAMPLES + "/variant.kolt", "variantKernel", [5, 10]),
]
for mode, src, kernel_name, seeds in MODES:
    LL = BUILD + f"/{mode}.ll"
    OBJ = BUILD + f"/{mode}.o"
    CAP = BUILD + f"/{mode}-capability.json"
    SNAP = BUILD + f"/{mode}-snapshot"
    os.makedirs(SNAP, exist_ok=True)
    rc, _, _ = run(["python3", COMPILER, src, LL,
                    "--metadata", DESCRIPTOR,
                    "--capability-report", CAP,
                    "--managed-out", MANAGED_OUT],
                   f"compile-{mode}.log", timeout=120)
    GEN_CS = MANAGED_OUT + "/ManagedCaller.cs"
    GEN_CSPROJ = MANAGED_OUT + "/EligibilityGenerated.csproj"
    if rc != 0 or not os.path.isfile(LL) or not os.path.isfile(GEN_CS) \
            or not os.path.isfile(GEN_CSPROJ) or not os.path.isfile(CAP):
        failures.append(f"compile-{mode}")
        continue
    shutil.copyfile(GEN_CS, SNAP + "/ManagedCaller.cs")
    shutil.copyfile(GEN_CSPROJ, SNAP + "/EligibilityGenerated.csproj")
    shutil.copyfile(LL, SNAP + "/eligibility.ll")
    shutil.copyfile(CAP, SNAP + "/eligibility-capability.json")
    with open(os.path.join(LOGS, f"generated-managed-source-{mode}.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# generated managed caller/adapter from Kolt sample mode={mode} recorded_utc={now()}\n")
        fh.write(f"compiler={COMPILER} sha256={sha(COMPILER)}\n")
        fh.write(f"sample={src} sha256={sha(src)}\n")
        fh.write(f"ManagedCaller.cs sha256={sha(GEN_CS)} size={os.path.getsize(GEN_CS)}\n")
        fh.write(f"EligibilityGenerated.csproj sha256={sha(GEN_CSPROJ)} size={os.path.getsize(GEN_CSPROJ)}\n")
        fh.write("--- ManagedCaller.cs ---\n" + open(GEN_CS, encoding="utf-8").read())
        fh.write("--- EligibilityGenerated.csproj ---\n" + open(GEN_CSPROJ, encoding="utf-8").read())
    for tag, argv, env in [
        (f"opt-verify-{mode}.log", [OPT, "-disable-output", "-passes=verify", LL], ENV_LLVM),
        (f"llc-{mode}.log", [LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0",
                             LL, "-o", OBJ], ENV_LLVM),
        (f"nm-{mode}.log", [LLVM_NM, OBJ], ENV_LLVM),
        (f"objdump-{mode}.log", [LLVM_OBJDUMP, "-d", OBJ], ENV_LLVM),
        (f"gcc-link-{mode}.log", [GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                                  "-shared", "-fPIC", BRIDGE, OBJ, "-o", LIB], None),
        (f"nm-lib-{mode}.log", [LLVM_NM, "-D", LIB], ENV_LLVM),
        (f"objdump-lib-{mode}.log", [LLVM_OBJDUMP, "-d", LIB], ENV_LLVM),
    ]:
        rc2, _, _ = run(argv, tag, timeout=180, env=env)
        if rc2 != 0 or (tag.startswith("llc") and not os.path.isfile(OBJ)) \
                or (tag.startswith("gcc") and not os.path.isfile(LIB)):
            failures.append(tag)
    if os.path.isfile(OBJ):
        shutil.copyfile(OBJ, SNAP + "/eligibility.o")
    if os.path.isfile(LIB):
        shutil.copyfile(LIB, SNAP + "/libeligibility.so")
    if dotnet_build(GEN_CSPROJ, BUILD + "/generated-out", f"build-generated-{mode}.log") != 0 \
            or not os.path.isfile(GENERATED_DLL):
        failures.append(f"build-generated-{mode}")
    if os.path.isfile(LIB):
        os.makedirs(BUILD + "/host-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/host-out/libeligibility.so")
        os.makedirs(BUILD + "/generated-out", exist_ok=True)
        shutil.copyfile(LIB, BUILD + "/generated-out/libeligibility.so")
        print(f"copied libeligibility.so ({mode}) to host-out/generated-out sha256={sha(LIB)}")
    if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(GENERATED_DLL):
        rc, out, _ = run([INSPECTOR_EXE, GENERATED_DLL, "metadata"],
                         f"metadata-inspector-generated-{mode}.log", timeout=120, env=ENV_DOTNET)
        if rc != 0 or "Method=managedCaller" not in out or "Method=AdjustRoute" not in out \
                or "PinvokeImpl" not in out:
            failures.append(f"inspect-generated-metadata-{mode}")
        rc2, out2, _ = run([INSPECTOR_EXE, GENERATED_DLL, "il"],
                           f"il-inspector-generated-{mode}.log", timeout=120, env=ENV_DOTNET)
        if rc2 != 0 or f"EntryPoint={kernel_name}" not in out2 \
                or "CallConvCdecl" not in out2 or "CallConvSuppressGCTransition" in out2 \
                or f"Native_{kernel_name}" not in out2 or "AdjustRoute" not in out2:
            failures.append(f"inspect-generated-il-{mode}")
    if dotnet_build(STEP + "/host/EligibilityHost.csproj",
                    BUILD + "/host-out", f"build-host-{mode}.log") != 0 \
            or not os.path.isfile(HOST_EXE):
        failures.append(f"build-host-{mode}")
        continue
    if os.path.isfile(LIB):
        shutil.copyfile(LIB, BUILD + "/host-out/libeligibility.so")
        shutil.copyfile(LIB, BUILD + "/generated-out/libeligibility.so")
    if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(HOST_DLL):
        rc, out, _ = run([INSPECTOR_EXE, HOST_DLL, "metadata"],
                         f"metadata-inspector-host-{mode}.log", timeout=120, env=ENV_DOTNET)
        if rc != 0 or "Method=Main" not in out:
            failures.append(f"inspect-host-metadata-{mode}")
        rc2, out2, _ = run([INSPECTOR_EXE, HOST_DLL, "il"],
                           f"il-inspector-host-{mode}.log", timeout=120, env=ENV_DOTNET)
        if rc2 != 0 or "EligibilityGenerated.ManagedCaller.managedCaller" not in out2 \
                or "GetFunctionPointerForDelegate" not in out2 \
                or "GCHandle.Alloc" not in out2 or "GCHandle.Free" not in out2 \
                or f"Native_{kernel_name}" in out2 \
                or f"EntryPoint={kernel_name}" in out2:
            failures.append(f"inspect-host-il-{mode}")
    for seed in seeds:
        adapter_arg, mid, expected = expected_for(mode, seed)
        rc, out, err = run([HOST_EXE, mode, str(seed)], f"run-{mode}-seed{seed}.log",
                           timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"step48 eligibility execution mode={mode}: seed={seed} adapterArg={adapter_arg} mid={mid} result={expected}; generated stub+adapter used, native continuation (stage2) consumes mid; Triple never invoked")
        problems = check_run(out, mode, seed)
        result_line = next((ln for ln in (out or "").splitlines() if ln.startswith("RESULT=")), "")
        ok = (rc == 0 and result_line.startswith("RESULT=OK ") and err == "" and not problems)
        summary.append((f"{mode}-seed{seed}", rc, result_line, ok))
        if not ok:
            failures.append(f"run-{mode}-seed{seed}")
            for p in problems[:10]:
                print(f"  run problem {mode} seed{seed}: {p}")

if os.path.isfile(HOST_EXE) and os.path.isfile(LIB):
    for argv, logname, label in [
        ([HOST_EXE], "run-usage-noargs.log", "no-args"),
        ([HOST_EXE, "variant"], "run-usage-noseed.log", "no-seed"),
        ([HOST_EXE, "bogusmode", "5"], "run-usage-badmode.log", "bad-mode"),
        ([HOST_EXE, "original", "notanint"], "run-usage-badseed.log", "bad-seed"),
    ]:
        rc, out, err = run(argv, logname, timeout=60, env=ENV_HOST, subsir=RUNS,
                           extra=f"expected-negative usage ({label}): declared exit=2")
        okk = (rc == 2 and "usage:" in err)
        summary.append((f"usage-{label}", rc, f"exit={rc} expected=2", okk))
        if not okk:
            failures.append(f"run-{logname}")

with open(os.path.join(LOGS, "eligibility-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step48 eligibility execution summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
    fh.write(f"libeligibility_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\n")
    fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
    fh.write(f"compiler_sha256={sha(COMPILER)}\n")
    for mode, src, _k, _s in MODES:
        fh.write(f"{mode}_sample_sha256={sha(src)}\n")
        snap_ll = BUILD + f"/{mode}-snapshot/eligibility.ll"
        snap_cap = BUILD + f"/{mode}-snapshot/eligibility-capability.json"
        fh.write(f"{mode}_ll_sha256={sha(snap_ll) if os.path.isfile(snap_ll) else 'MISSING'}\n")
        fh.write(f"{mode}_capability_sha256={sha(snap_cap) if os.path.isfile(snap_cap) else 'MISSING'}\n")
    fh.write(f"host_sha256={sha(STEP + '/host/Program.cs')}\n")
    fh.write("note: original mode = Step 40 sample byte-identical; variant mode differs in native names, adapter argument expression, helper call and arithmetic, so identical ADAPTER_ROUTE decisions there distinguish rule 105-S4 from one-file/template recognition\n")

with open(os.path.join(LOGS, "artifact-manifest.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    for root, dirs, files in os.walk(BUILD):
        dirs.sort()
        for fn in sorted(files):
            p = os.path.join(root, fn)
            if "/obj/" in p:
                continue
            try:
                fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
            except OSError as e:
                fh.write(f"{os.path.relpath(p, STEP)} ERROR {e}\n")

print(f"failures={failures}")
sys.exit(0 if not failures else 1)
