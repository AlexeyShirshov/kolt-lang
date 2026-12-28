#!/usr/bin/env python3
"""Step 62 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering with the single
synchronized claim protocol + step-31 fault branch in the resume
segment, compiler/bridge byte-identical to accepted steps 31/61) ->
legacy LLVM 14 coroutine lowering -> native object -> native bridge ->
managed adapter -> real CLR Task<int> awaited from generated code.
Credited ordering (mode=faultmig, step 64): the generated coroutine
runs on loop-owner thread A, observes the SAME real Task<int> pending
(completed=False), records probe_before (OS TID A) inside the
generated coroutine immediately before coro.suspend, and genuinely
suspends returning control to the loop. The native caller then
acknowledges the yield (stage11->stage5 deferred, outcome=0/claim=0),
the loop makes progress while the Task stays Pending, and only then
the fixture faults the SAME Task (FaultPending, code 31031). Its CLR
continuation runs on a distinct thread-pool thread B (fixture TCS
with RunContinuationsAsynchronously), calls the native C ABI
trampoline directly (stage1/stage6, origin=1, single cmpxchg claim),
and the SAME frame resumes on B: probe_after, the first
resume-segment instruction inside the generated coroutine, records
OS TID B != A with A still alive (bridge /proc check + managed
IsAlive at continuation enter), same token/child frame/seqs 1/1.
The resumed fault branch then extracts the terminal fault on B
exactly once (faultExtractOsTid == probe_after TID, no Task.Result
access, no managed unwinding through the C ABI) and the native
caller receives exactly one fault (kind=2, code=31031).
faultinline/faultbefore/faultdiag/plain-fault/after regressions run
on the same library;
fastcompleted/obtain are controls; integer slice and unsupported
probes as in step 31/61. Exit 0 iff every required run behaved as above.
"""
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step64"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_fault_native.py"
PREDICATE = STEP + "/faultmig_predicate64.py"
BRIDGE = STEP + "/bridge/bridge.c"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_CONFIG = LLVM_BIN + "/llvm-config"
LLVM_NM = LLVM_BIN + "/llvm-nm"
LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
LD_PATH = (LLVM14 + "/usr/lib/llvm-14/lib:"
           + LLVM14 + "/usr/lib/x86_64-linux-gnu")
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
CAPREPORT = BUILD + "/faultawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
FAULT_HOST = BUILD + "/host-fault-out/FaultHost"
INLINE_HOST = BUILD + "/host-inline-out/FaultInlineHost"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"
STEP29 = WT + "/.pdca/issue-104-105/rv1/step29"
STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"
STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"
STEP61 = WT + "/.pdca/issue-104-105/rv1/step61"
STEP62 = WT + "/.pdca/issue-104-105/rv1/step62"
STEP63 = WT + "/.pdca/issue-104-105/rv1/step63"
FAULT_RESULT = "-987654321"

os.makedirs(LOGS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ)
ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_DOTNET["LD_LIBRARY_PATH"] = LD_PATH


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(argv, logname, cwd=WT, timeout=180, env=None, extra=""):
    log = os.path.join(LOGS, logname)
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, env=env)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except FileNotFoundError as e:
        rc, out, err = 127, "", f"FileNotFoundError: {e}\n"
    except subprocess.TimeoutExpired as e:
        rc, out, err = 124, (e.stdout or ""), (e.stderr or "") + "\nTIMEOUT\n"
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

# --- environment inventory ---
for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
    ("env-git-status.log", ["git", "status", "--porcelain", "--untracked-files=all"], None),
    ("env-python-version.log", ["python3", "--version"], None),
    ("env-dotnet-version.log", [DOTNET, "--version"], ENV_DOTNET),
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_CONFIG, "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
]:
    rc, _, _ = run(argv, name, env=env)
    if rc != 0:
        failures.append(name)

STEP30_PINS = {
    "compiler/kolt_handoff_native.py": "333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b",
    "observation-step30.md": "5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e",
    "bridge/bridge.c": "8a802f9a3c70ad13f0a5cbc760ec04260e7faa7273d3ba0fa80e1a686e2d55d8",
    "host/Program.cs": "8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5",
    "fixture-completed/Reader.cs": "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
    "fixture-pending/Reader.cs": "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
    "fixture-inline/Reader.cs": "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27",
}
STEP29_PINS = {
    "compiler/kolt_migration_native.py": "e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306",
    "observation-step29.md": "68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875",
}
STEP28_PINS = {
    "compiler/kolt_pending_native.py": "eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
    "observation-step28.md": "83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
}
STEP27_PINS = {
    "compiler/kolt_fastawait_native.py": "b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
    "observation-step27.md": "eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
}
STEP26_PINS = {
    "compiler/kolt_task_native.py": "0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
    "observation-step26.md": "688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
}
STEP25_PINS = {
    "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
    "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
}
STEP24_PINS = {
    "fixture/Reader.cs": "13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
    "fixture/out/InteropProbe.dll": "6dbcaf7a2b0357824750612957ec27c61b319bd36a9570e163cdeae485e5c7c4",
}
STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}
STEP61_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step61.md": "e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d",
    "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
    "diag_predicate61.py": "c8a4fb2c68d3f87245c8633ce5a803051aca0e487d622754a41c85838f6db3ec",
    "run_step61.py": "406d4608fde2bdaec3d5084ff5efc131c669e61094625a41d24df9cf1cd243d3",
}
STEP62_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step62.md": "d1b180fa984c437e1086fc5074a5f5550106a5d8b4d0af1aed9c39d0c389dbc3",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "cd6d43c8747abe2da00be8c37bf0ad293c4d7eddcab125fbb406d17b7cfaa214",
    "fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
    "earlyfault_predicate62.py": "1050919819718a7a431ee91621ff3d567b205ea7402a749bdb64546ab69c1d3c",
    "run_step62.py": "12962e980fe6dd204acc5368d0b66c9e912569e17ceef06be3a9b3d0521723aa",
    "verify_step62.py": "b60186d25e9cf9a13c88ef5332025883dc843b11583ceb835a98ab9591c6f366",
}
STEP63_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step63.md": "0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac",
    "fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
    "inlinefault_predicate63.py": "9545802250d4da4bb1a4c10d0a6a7be519af98c0ed3f36fe798e6c2991d68ef5",
    "run_step63.py": "2a3c0bf5e54c311aede08486e82130ded87023938426b1effbdf980e82fe2f6c",
    "verify_step63.py": "0e099034fd1aba262edace9d0f61202c11be74f16482f703f2fa419b4dad52c4",
}
inv = os.path.join(LOGS, "env-tool-identity.log")
with open(inv, "w", encoding="utf-8") as fh:
    fh.write(f"# tool/source identity recorded_utc={now()}\n")
    fh.write(f"LD_LIBRARY_PATH_for_llvm_tools={LD_PATH}\n")
    fh.write("note: extracted LLVM tools run with the LD_LIBRARY_PATH above "
             "(rpath caveat from plan-step64-boundary.md); own binaries use "
             "the system toolchain.\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_CONFIG),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET), ("compiler", COMPILER),
                     ("bridge", BRIDGE)]:
        if os.path.isfile(p):
            fh.write(f"{label}={p}\n{label}_exists=True size={os.path.getsize(p)} "
                     f"sha256={sha(p)}\n")
        else:
            fh.write(f"{label}={p}\n{label}_exists=False\n")
            failures.append(f"missing-{label}")
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step64-boundary.md')}\n")
    prov = WT + "/.pdca/issue-104-105/rv1/logs/provisioning-llvm14-userlocal.log"
    fh.write(f"provisioning_log_sha256={sha(prov) if os.path.isfile(prov) else 'MISSING'} "
             f"expected=99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070\n")
    for fn in sorted(os.listdir(SAMPLES)):
        p = os.path.join(SAMPLES, fn)
        fh.write(f"sample {fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for label, base, pins in [("step30-pin", STEP30, STEP30_PINS),
                              ("step29-pin", STEP29, STEP29_PINS),
                              ("step28-pin", STEP28, STEP28_PINS),
                              ("step27-pin", STEP27, STEP27_PINS),
                              ("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS),
                              ("step31-pin", STEP31, STEP31_PINS),
                              ("step61-pin", STEP61, STEP61_PINS),
                              ("step62-pin", STEP62, STEP62_PINS),
                               ("step63-pin", STEP63, STEP63_PINS)]:
        for rel, expected in pins.items():
            p = os.path.join(base, rel)
            actual = sha(p) if os.path.isfile(p) else "MISSING"
            ok = actual == expected
            fh.write(f"{label} {rel} sha256={actual} expected={expected} match={ok}\n")
            if not ok:
                failures.append(f"{label}-{rel}")
print("env-tool-identity.log: written")

# --- .NET builds ---------------------------------------------------------------
def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                    "-v", "q", "--nologo"], logname, timeout=300, env=ENV_DOTNET)
    return rc

FIXTURE_DLL = {}
for tag, fx in [("completed", "fixture-completed"), ("pending", "fixture-pending"),
                ("faultdiag", "fixture-faultdiag"), ("faultinline", "fixture-faultinline")]:
    if dotnet_build(STEP + f"/{fx}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step64Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step64Inspector"


def resolve_blob(out):
    m = re.search(r"SignatureBlobHex=([0-9A-Fa-f]+)", out or "")
    if not m:
        return None
    blob = m.group(1).lower()
    coded = int(blob[8:10], 16)
    kind, row = coded & 3, coded >> 2
    refs = {}
    for rm in re.finditer(r"TypeRefRow=(\d+) Name=(\S+) Namespace=(\S+)", out or ""):
        refs[int(rm.group(1))] = (rm.group(2), rm.group(3))
    name, ns = refs.get(row, (None, None))
    return (blob, kind, row, name, ns, blob[12:14])


def inspect(dll, logname):
    if not (os.path.isfile(INSPECTOR_EXE) and os.path.isfile(dll)):
        failures.append(f"inspect-inputs-{logname}")
        return None
    rc, out, _ = run([INSPECTOR_EXE, dll], logname, timeout=120, env=ENV_DOTNET)
    if rc != 0:
        failures.append(logname)
    return resolve_blob(out)


resolved = {tag: inspect(FIXTURE_DLL[tag], f"metadata-inspector-{tag}.log")
            for tag in ("completed", "pending", "faultdiag", "faultinline")}
resolved_step24 = inspect(STEP24 + "/fixture/out/InteropProbe.dll",
                          "metadata-inspector-step24.log")
rc_ = resolved["completed"]
blob_completed = rc_[0] if rc_ else None
descriptor = {
    "assemblyName": "InteropProbe",
    "type": "InteropProbe.Reader",
    "method": "ReadAsync",
    "isStatic": True,
    "genericParameterCount": 0,
    "signatureBlobHex": blob_completed,
    "returnCodedKind": rc_[1] if rc_ else None,
    "returnTypeRefRow": rc_[2] if rc_ else None,
    "returnTypeRefName": rc_[3] if rc_ else None,
    "returnTypeRefNamespace": rc_[4] if rc_ else None,
    "returnGenericArgElementType": rc_[5] if rc_ else None,
}
with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
    json.dump(descriptor, fh, indent=2, sort_keys=True)
    fh.write("\n")
tampered = dict(descriptor)
if blob_completed:
    tampered["signatureBlobHex"] = blob_completed[:12] + "09" + blob_completed[14:]
    tampered["returnGenericArgElementType"] = "09"
with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
    json.dump(tampered, fh, indent=2, sort_keys=True)
    fh.write("\n")
print(f"metadata-descriptor.json written blob={blob_completed}")


def _identity(r):
    return (r[1], r[3], r[4], r[5]) if r else None


with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# metadata blob compare recorded_utc={now()}\n")
    for tag in ("completed", "pending", "faultdiag", "faultinline"):
        fh.write(f"{tag}_fixture_blob={resolved[tag]}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local.\n")
    for tag in ("completed", "pending", "faultdiag", "faultinline"):
        fh.write(f"resolved_{tag}={_identity(resolved[tag])}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "faultdiag", "faultinline"))
    fh.write(f"all_resolved_equal={all_eq}\n")
    for tag in ("completed", "pending", "faultdiag", "faultinline"):
        p = FIXTURE_DLL[tag]
        fh.write(f"{tag}_dll_sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"step24_dll_sha256={sha(STEP24 + '/fixture/out/InteropProbe.dll')}\n")
EXPECTED_IDENTITY = (1, "Task`1", "System.Threading.Tasks", "08")
if not all_eq or _identity(resolved_step24) != EXPECTED_IDENTITY:
    failures.append("metadata-resolved-identity-mismatch")

if dotnet_build(STEP + "/host-completed/MigrationCompletedHost.csproj",
                BUILD + "/host-completed-out", "build-host-completed.log") != 0 \
        or not os.path.isfile(COMPLETED_HOST):
    failures.append("build-host-completed")
if dotnet_build(STEP + "/host-fault/FaultHost.csproj",
                BUILD + "/host-fault-out", "build-host-fault.log") != 0 \
        or not os.path.isfile(FAULT_HOST):
    failures.append("build-host-fault")
if dotnet_build(STEP + "/host-inline/FaultInlineHost.csproj",
                BUILD + "/host-inline-out", "build-host-inline.log") != 0 \
        or not os.path.isfile(INLINE_HOST):
    failures.append("build-host-inline")


def build_pend(src, ll, lowered, obj, lib, tag, metadata=DESCRIPTOR, capreport=None, timeout=120):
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


def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def _ordered(out, marks):
    idx = [out.find(m) for m in marks]
    return all(i >= 0 for i in idx) and idx == sorted(idx)


def loop_progress_pending(out):
    lines = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_PROGRESS")]
    disp = [ln for ln in (out or "").splitlines() if ln.startswith("LOOP_DISPATCH_EXECUTED")]
    return (len(lines) == 3
            and all("taskState=Pending" in ln and "tokenDone=0" in ln and "claim=0" in ln
                    for ln in lines)
            and len(disp) == 3
            and all("taskState=Pending" in ln for ln in disp))


def fault_order_ok(out, mode="fault"):
    marks = [
        f"SUPERVISOR_START mode={mode}", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_FAULTING_GATE", "HOST_FAULT_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"]
    if mode == "faultdiag":
        i = marks.index("TASK_FAULT_EXTRACT ")
        marks.insert(i, "DIAG_MESSAGE_GETTER_ATTEMPT ")
    return _ordered(out, marks)


def after_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=after", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_COMPLETING_GATE", "HOST_GATE_COMPLETED", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
        "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def faultbefore_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=faultbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_FAULTING_GATE_BEFORE_ACK", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "HOST_FAULT_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def faultinline_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=faultinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
        "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "CONTINUATION_REGISTERED", "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN",
        "HOST_YIELD_OBSERVED", "HOST_DEFERRED_OBSERVED_INLINE",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "DIAG_MESSAGE_GETTER_ATTEMPT ",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_ACK_RETURN", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical fault build + runs ----------------------------------------------
LIB = BUILD + "/libfaultawait.so"
summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for label, seed, logname in [("seed7-run1", "7", "run-faultmig-001.log"),
                                 ("seed7-run2", "7", "run-faultmig-002.log"),
                                 ("seed0", "0", "run-faultmig-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultmig", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultmig run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31031 origin=1 faultMig=1 (probe_before TID A -> suspend return -> ack stage5 deferred -> loop Pending -> same Task Faulted after ack -> continuation on distinct B stage1/stage6 -> probe_after distinct B same frame A alive -> fault extracted on B exactly once)\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "faultmig")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultmig-{label}", rc, rl, ok_order, ok_loop))
        m_bt = re.search(r"\bbeforeTid=(\d+)", rl)
        m_at = re.search(r"\bafterTid=(\d+)", rl)
        m_fx = re.search(r"\bfaultExtractOsTid=(\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_fx and m_at.group(1) != m_bt.group(1) and m_at.group(1) == m_fx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \
                or "faultMig=1" not in rl or "earlyFault=0" not in rl or "inlineFault=0" not in rl \
                or "continuationResult=-987654321" not in rl or "ack_result=-2147483647" not in rl \
                or "loopDispatched=3" not in rl \
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \
                or "bridgeResult=0" not in rl or "aAliveAtAfter=1" not in rl \
                or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \
                or "DIAG_MESSAGE_GETTER_ATTEMPT" in out \
                or out.count("RESUME_TRACE stage=5 ") != 1 or out.count("RESUME_TRACE stage=4 ") != 0 \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultmig-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultinline-001.log"),
                                 ("seed7-run2", "7", "run-faultinline-002.log"),
                                 ("seed0", "0", "run-faultinline-seed0.log")]:
        rc, out, _ = run([INLINE_HOST, "faultinline", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultinline run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=2 inlineAlready=1 (pending query -> same Task Faulted inside active registration -> inline continuation stage4 deferred on A -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack claim resumes same frame; Message getter step63 throws after ack and is caught protected)\n")
        rl = result_line_of(out)
        ok_order = faultinline_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"faultinline-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=2" not in rl \
                or "inlineFault=1" not in rl or "inlineAlready=1" not in rl or "inlineGateRet=1" not in rl \
                or "earlyFault=0" not in rl or "deferredBeforeAck=0" not in rl \
                or "continuationResult=-2147483647" not in rl or "ack_result=-987654321" not in rl \
                or "loopDispatched=0" not in rl \
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \
                or "faultSecondType=System.InvalidOperationException" not in rl \
                or "faultSecondMessage=second-exception-from-Message-getter-step63-diag" not in rl \
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \
                or "HOST_FAULTING_GATE_BEFORE_ACK" in out or "HOST_FAULT_GATE_DONE_BEFORE_ACK" in out \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultinline-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultbefore-001.log"),
                                 ("seed7-run2", "7", "run-faultbefore-002.log"),
                                 ("seed0", "0", "run-faultbefore-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultbefore", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultbefore run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=2 deferredBeforeAck=1 (FAULT published after ramp return before yield ack via stage4 deferred; ack claim then resumes same frame; Message getter throws after ack and is caught protected)\n")
        rl = result_line_of(out)
        ok_order = faultbefore_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"faultbefore-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=2" not in rl \
                or "earlyFault=1" not in rl or "deferredBeforeAck=1" not in rl \
                or "continuationResult=-2147483647" not in rl or "ack_result=-987654321" not in rl \
                or "loopDispatched=0" not in rl \
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \
                or "faultSecondType=System.InvalidOperationException" not in rl \
                or "faultSecondMessage=second-exception-from-Message-getter-step61-diag" not in rl \
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultbefore-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-faultdiag-001.log"),
                                 ("seed7-run2", "7", "run-faultdiag-002.log"),
                                 ("seed0", "0", "run-faultdiag-seed0.log")]:
        rc, out, _ = run([FAULT_HOST, "faultdiag", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical faultdiag run {label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31061 origin=1 (ack proven before FaultPendingBadMessage on the same task; Message getter throws on the async path and is caught protected)\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "faultdiag")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultdiag-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31061" not in rl or "origin=1" not in rl \
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \
                or "bridgeResult=0" not in rl or "faultMessageDiag=caught-threw" not in rl \
                or "faultSecondType=System.InvalidOperationException" not in rl \
                or "faultSecondMessage=second-exception-from-Message-getter-step61-diag" not in rl \
                or out.count("DIAG_MESSAGE_GETTER_ATTEMPT ") != 1 \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultdiag-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([FAULT_HOST, "fault", LIB, seed],
                         f"run-faultreg-{label}.log", timeout=60,
                         env=ENV_DOTNET,
                         extra=f"plain fault regression (same executable/library) faultreg-{label} seed={seed} expected_result={FAULT_RESULT} faultKind=2 faultCode=31031 origin=1\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out, "fault")
        ok_loop = loop_progress_pending(out)
        summary.append((f"faultreg-{label}", rc, rl, ok_order, ok_loop))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \
                or "resultExtracts=0" not in rl or "faultExtracts=1" not in rl \
                or "bridgeResult=0" not in rl or "DIAG_MESSAGE_GETTER_ATTEMPT" in out \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop:
            failures.append(f"run-faultreg-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([FAULT_HOST, "after", LIB, seed],
                         f"run-after-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"success regression (same executable/library) after-{label} seed={seed} expected {expected} faultKind=0\n")
        rl = result_line_of(out)
        ok_order = after_order_ok(out)
        summary.append((f"after-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "faultKind=0" not in rl or "faultCode=0" not in rl or "origin=1" not in rl \
                or "CHECK_FAIL" in out or not ok_order:
            failures.append(f"run-after-{label}")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/claim/fault query\n")
    rl = result_line_of(out)
    summary.append(("fastcompleted-seed7", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl \
            or "claim=0" not in rl or "CORO_PROBE" in out or "CHECK_FAIL" in out \
            or "fastcompleted faultKind/code/queries=0/0/0/0" not in out:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([FAULT_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (fault fixture), no fault-path credit\n")
    rl = result_line_of(out)
    summary.append(("obtain", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "CORO_PROBE" in out or "CHECK_FAIL" in out:
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "fault-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical fault + after-regression + fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: faultmig runs (credited) = probe_before TID A inside generated coroutine -> suspend return -> ack stage11/stage5 deferred -> loop progress while Pending -> HOST_FAULTING_GATE same Task Faulted after ack -> CLR continuation on distinct B -> stage1/stage6 origin=1 -> CORO_PROBE_AFTER distinct TID B same frame A alive -> TASK_FAULT_EXTRACT on B code 31031 -> stage2/3. faultinline runs (regression) = pending query -> REGISTER_INLINE_GATE (same Task Faulted inside registration) -> inline continuation stage1/stage4 deferred on A -> CONTINUATION_REGISTERED -> suspend return -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> probe_after on A -> DIAG_MESSAGE_GETTER_ATTEMPT (step63 secondary) -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. faultbefore runs (regression) = ramp return -> HOST_FAULTING_GATE_BEFORE_ACK -> same Task Faulted "
             "-> continuation stage1/stage4 deferred (ack=0 claim=0 resume=0, no extraction) -> "
             "HOST_DEFERRED_OBSERVED_BEFORE_ACK -> ack stage11/stage6 origin=2 -> probe_after on A -> "
             "DIAG_MESSAGE_GETTER_ATTEMPT -> TASK_FAULT_EXTRACT caught-threw code 31061 -> stage2/3 -> ack returns fault. "
             "faultdiag runs = accepted step61 after-ordering regression (origin=1); plain faultreg = step31 order "
             "(31031, no getter attempt). after regression = CompletePending order (faultKind=0). "
             "fastcompleted/obtain controls earn no fault credit; faultinline/faultbefore same-thread fault runs earn NO migration credit (faultmig credited only).\n")
print("fault-summary.log: written")

# --- fault predicate receipts ----------------------------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("faultmig-001", "faultmig", "run-faultmig-001.log", 0),
    ("faultmig-seed0", "faultmig", "run-faultmig-seed0.log", 0),
    ("faultinline-001", "faultinline", "run-faultinline-001.log", 0),
    ("faultinline-seed0", "faultinline", "run-faultinline-seed0.log", 0),
    ("faultbefore-001", "faultbefore", "run-faultbefore-001.log", 0),
    ("faultdiag-001", "faultdiag", "run-faultdiag-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("faultinline-on-faultdiag", "faultinline", "run-faultdiag-001.log", 1),
    ("faultinline-on-faultbefore", "faultinline", "run-faultbefore-001.log", 1),
    ("faultinline-on-after", "faultinline", "run-after-seed7.log", 1),
    ("faultinline-on-faultreg", "faultinline", "run-faultreg-seed7.log", 1),
    ("faultinline-on-fastcompleted", "faultinline", "run-fastcompleted-001.log", 1),
    ("faultinline-on-obtain", "faultinline", "run-obtain-001.log", 1),
    ("faultbefore-on-faultinline", "faultbefore", "run-faultinline-001.log", 1),
    ("faultdiag-on-faultinline", "faultdiag", "run-faultinline-001.log", 1),
    ("fault-on-faultinline", "fault", "run-faultinline-001.log", 1),
    ("after-on-faultinline", "after", "run-faultinline-001.log", 1),
    ("faultbefore-on-faultdiag", "faultbefore", "run-faultdiag-001.log", 1),
    ("faultdiag-on-faultbefore", "faultdiag", "run-faultbefore-001.log", 1),
    ("faultbefore-on-after", "faultbefore", "run-after-seed7.log", 1),
    ("faultdiag-on-fault", "faultdiag", "run-faultreg-seed7.log", 1),
    ("fault-on-faultdiag", "fault", "run-faultdiag-001.log", 1),
    ("faultdiag-on-after", "faultdiag", "run-after-seed7.log", 1),
    ("after-on-faultdiag", "after", "run-faultdiag-001.log", 1),
    ("faultdiag-on-fastcompleted", "faultdiag", "run-fastcompleted-001.log", 1),
    ("faultdiag-on-obtain", "faultdiag", "run-obtain-001.log", 1),
    ("faultmig-on-faultinline", "faultmig", "run-faultinline-001.log", 1),
    ("faultmig-on-faultbefore", "faultmig", "run-faultbefore-001.log", 1),
    ("faultmig-on-faultdiag", "faultmig", "run-faultdiag-001.log", 1),
    ("faultmig-on-faultreg", "faultmig", "run-faultreg-seed7.log", 1),
    ("faultmig-on-after", "faultmig", "run-after-seed7.log", 1),
    ("faultmig-on-fastcompleted", "faultmig", "run-fastcompleted-001.log", 1),
    ("faultmig-on-obtain", "faultmig", "run-obtain-001.log", 1),
    ("faultinline-on-faultmig", "faultinline", "run-faultmig-001.log", 1),
    ("faultbefore-on-faultmig", "faultbefore", "run-faultmig-001.log", 1),
    ("faultdiag-on-faultmig", "faultdiag", "run-faultmig-001.log", 1),
    ("fault-on-faultmig", "fault", "run-faultmig-001.log", 1),
    ("after-on-faultmig", "after", "run-faultmig-001.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"predicate mode={mode} trace={logname} expected_exit={expect_rc}\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-fault-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# fault predicate receipts recorded_utc={now()}\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\n")
    fh.write("note: faultmig traces accepted (exit 0) only under faultmig (distinct in-coroutine TIDs A->B on the fault path required); faultinline traces only under faultinline; faultbefore traces only under faultbefore; faultdiag traces only under faultdiag; "
             "plain fault trace only under fault; after trace only under after; all other cross-mode traces (incl. faultmig rejecting same-thread inline/before fault traces) and "
             "fastcompleted/obtain controls rejected (exit 1) -- acceptance cannot be an artifact of the shared "
             "fault sentinel alone, and after/faultbefore orderings are distinguished by stage4/stage5 and origin.\n")
print("regression-fault-summary.log: written")

# --- same-path body sensitivity --------------------------------------------------
SENS = STEP + "/sensitivity"
WORK = SENS + "/work"
PRES = SENS + "/preserved"
os.makedirs(WORK, exist_ok=True)
CALL_SRC = open(SAMPLES + "/migrationawait.kolt", encoding="utf-8").read()
NOCALL_SRC = ("fun readValue(seed: Int): Int {\n"
              "    return seed + 35\n"
              "}\n"
              "\n"
              "fun caller(seed: Int): Int {\n"
              "    return readValue(seed)\n"
              "}\n"
              "\n"
              "fun obtainTask(): OpaqueTask {\n"
              "    return 0\n"
              "}\n")


def sens_variant(name, source_text, mode, host=None):
    work_kolt = WORK + "/fast.kolt"
    with open(work_kolt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(source_text)
    ok = build_pend(work_kolt, WORK + "/fast.ll", WORK + "/fast-lowered.ll",
                    WORK + "/fast.o", WORK + "/libfaultawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([(host or FAULT_HOST), mode, WORK + "/libfaultawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode in ("fault", "faultdiag", "faultbefore", "faultinline", "faultmig") else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " ") or "CHECK_FAIL" in (out or ""):
        failures.append(f"sens-run-{name}")
    if mode in ("fault", "faultdiag", "faultbefore", "faultinline", "faultmig") and f"result={FAULT_RESULT}" not in (out or ""):
        failures.append(f"sens-run-{name}-fault-result")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libfaultawait.so", "fast-capability.json"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "faultmig")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libfaultawait.so; host <mode> <work>/libfaultawait.so 7 (same fault host binary both variants). "
             "Only the function bodies of work/fast.kolt differ (Reader call + await "
             "vs const 35 / return 0); signatures, paths, bridge and host binary identical.\n")

    def grab(text, key):
        line = result_line_of(text)
        m = re.search(rf"\b{key}=([^\s]+)", line)
        return m.group(1) if m else "?"
    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')} "
             f"faultKind={grab(sens_call_out, 'faultKind')} faultCode={grab(sens_call_out, 'faultCode')}\n")
    fh.write(f"nocall_variant invocations={grab(sens_nocall_out, 'invocations')} "
             f"bridgeRead={grab(sens_nocall_out, 'bridgeRead')} result={grab(sens_nocall_out, 'result')}\n")
    for name in ("call", "nocall"):
        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libfaultawait.so", "fast-capability.json"):
            p = os.path.join(PRES, name, fn)
            if os.path.isfile(p):
                fh.write(f"preserved/{name}/{fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
print("sensitivity-summary.log: written")

# --- preserved integer slice through the new compiler --------------------------
HOST_TEMPLATE = """#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
int32_t {symbol}({decl});
static int parse32(const char *s, int32_t *out) {{
  char *end = NULL;
  errno = 0;
  long v = strtol(s, &end, 10);
  if (errno || end == s || *end != '\\0' || v < INT32_MIN || v > INT32_MAX) return 0;
  *out = (int32_t)v;
  return 1;
}}
int main(int argc, char **argv) {{
  if (argc != {argc}) {{ fprintf(stderr, "usage: %s {usage}\\n", argv[0]); return 2; }}
  int32_t args[{arity}];
  for (int i = 0; i < {arity}; i++) {{
    if (!parse32(argv[1 + i], &args[i])) {{
      fprintf(stderr, "usage: %s {usage}\\n", argv[0]);
      return 2;
    }}
  }}
  printf("%" PRId32 "\\n", {symbol}({callargs}));
  return 0;
}}
"""


def int_host_source(symbol, arity):
    decl = ", ".join(["int32_t"] * arity)
    usage = " ".join(["<int32>"] * arity)
    callargs = ", ".join(f"args[{i}]" for i in range(arity))
    return HOST_TEMPLATE.format(symbol=symbol, decl=decl, arity=arity,
                                argc=arity + 1, usage=usage, callargs=callargs)


int_summary = []
for variant, expected in [("int-v1", {(7, 5): "19", (0, 0): "-7"}),
                          ("int-v2", {(7, 5): "51", (0, 0): "11"})]:
    src = f"{SAMPLES}/{variant}.kolt"
    ll = f"{BUILD}/{variant}.ll"
    obj = f"{BUILD}/{variant}.o"
    rc, _, _ = run(["python3", COMPILER, src, ll], f"compile-{variant}.log")
    if rc != 0 or not os.path.isfile(ll):
        failures.append(f"compile-{variant}")
        continue
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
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
                    "-O0", ll_lowered, "-o", obj], f"llc-{variant}.log", env=ENV_LLVM)
    if rc != 0 or not os.path.isfile(obj):
        failures.append(f"llc-{variant}")
        continue
    rc, _, _ = run([LLVM_NM, obj], f"nm-{variant}.log", env=ENV_LLVM)
    if rc != 0:
        failures.append(f"nm-{variant}")
    ir_text = open(ll, encoding="utf-8").read()
    m = re.search(r"define i32 @([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)", ir_text)
    if not m:
        failures.append(f"hostgen-{variant}")
        continue
    symbol = m.group(1)
    arity = 0 if not m.group(2).strip() else len(m.group(2).split(","))
    host_c = f"{BUILD}/host-{variant}.c"
    with open(host_c, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(int_host_source(symbol, arity))
    exe = f"{BUILD}/native-{variant}"
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    host_c, obj, "-o", exe], f"link-{variant}.log")
    if rc != 0 or not os.path.isfile(exe):
        failures.append(f"link-{variant}")
        continue
    for idx, args in enumerate(sorted(expected), 1):
        rc, out, _ = run([exe] + [str(a) for a in args],
                         f"run-native-{variant}-{idx:02d}.log",
                         extra=f"variant={variant} args={list(args)}\n")
        result = out.strip()
        int_summary.append((variant, args, rc, result, expected[args]))
        if rc != 0 or result != expected[args]:
            failures.append(f"native-{variant}-{args}")

with open(os.path.join(LOGS, "int-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# integer slice (new compiler) recorded_utc={now()}\n")
    for variant, args, rc, result, exp in int_summary:
        fh.write(f"variant={variant} args={args} exit={rc} result={result!r} expected={exp!r} match={result == exp}\n")
print("int-summary.log: written")

# --- unsupported / binding failures ----------------------------------------------
unsupported_summary = []
UNSUPPORTED = ["u-suspend", "u-task-as-int", "u-await-non-task",
               "u-unknown-call", "u-await-in-return", "u-other-member",
               "u-two-awaits", "u-suspending-call"]
for stem in UNSUPPORTED:
    src = f"{SAMPLES}/{stem}.kolt"
    out_ll = f"{BUILD}/{stem}.ll"
    if os.path.exists(out_ll):
        os.remove(out_ll)
    rc, out, err = run(["python3", COMPILER, src, out_ll, "--metadata", DESCRIPTOR],
                       f"compile-{stem}.log")
    exists_after = os.path.exists(out_ll)
    unsupported_summary.append((stem, rc, "unsupported" in err, exists_after,
                                err.strip().splitlines()[0] if err.strip() else ""))
    if rc == 0 or "unsupported" not in err or exists_after:
        failures.append(f"unsupported-{stem}")

for name, argv, expected_substr in [
    ("no-metadata", ["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                     BUILD + "/migrationawait-nometadata.ll"], "metadata descriptor"),
    ("tampered-metadata", ["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                           BUILD + "/migrationawait-tampered.ll",
                           "--metadata", BUILD + "/metadata-descriptor-TAMPERED.json"],
     "metadata descriptor mismatch"),
]:
    target = argv[3]
    if os.path.exists(target):
        os.remove(target)
    rc, out, err = run(argv, f"compile-{name}.log")
    exists_after = os.path.exists(target)
    unsupported_summary.append((name, rc, expected_substr in err, exists_after,
                                err.strip().splitlines()[0] if err.strip() else ""))
    if rc == 0 or expected_substr not in err or exists_after:
        failures.append(f"binding-failure-{name}")

with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# unsupported/binding rejection summary recorded_utc={now()}\n")
    for stem, rc, has_diag, exists_after, first in unsupported_summary:
        fh.write(f"sample={stem} exit={rc} diagnostic_ok={has_diag} "
                 f"output_exists_after={exists_after} detail={first}\n")
print("unsupported-summary.log: written")

# --- artifact manifest -------------------------------------------------------------
man = os.path.join(LOGS, "artifact-manifest.log")
with open(man, "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    for label, p in [("fixture_completed_dll", FIXTURE_DLL["completed"]),
                     ("fixture_pending_dll", FIXTURE_DLL["pending"]),
                     ("fixture_faultdiag_dll", FIXTURE_DLL["faultdiag"]),
                     ("fixture_faultinline_dll", FIXTURE_DLL["faultinline"]),
                     ("descriptor", DESCRIPTOR)]:
        fh.write(f"{label} sha256={sha(p) if os.path.isfile(p) else 'MISSING'} "
                 f"size={os.path.getsize(p) if os.path.isfile(p) else 0}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read() if os.path.isfile(DESCRIPTOR) else "")
    if os.path.isfile(CAPREPORT):
        fh.write("--- capability report (canonical) ---\n")
        fh.write(open(CAPREPORT, encoding="utf-8").read())
    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-faultdiag-out",
                 "fixture-faultinline-out", "host-completed-out", "host-fault-out",
                 "host-inline-out", "inspector-out")
    for root, _dirs, files in os.walk(BUILD):
        rel_root = os.path.relpath(root, BUILD)
        if rel_root.split(os.sep)[0] in skip_dirs:
            continue
        for fn in sorted(files):
            p = os.path.join(root, fn)
            fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for root, _dirs, files in os.walk(PRES):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            fh.write(f"{os.path.relpath(p, STEP)} sha256={sha(p)} size={os.path.getsize(p)}\n")
print("artifact-manifest.log: written")

if failures:
    print("runner FAILURES:", failures)
    sys.exit(1)
print("runner done; failures=[]")
sys.exit(0)
