#!/usr/bin/env python3
"""Step 67 runner (cancelinline credited; step32 cancel protocol byte-identical): actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (coroutine pre-lowering with the single
synchronized claim protocol + step-32 cancel branch (and the retained
step-31 fault branch) in the resume segment) -> legacy LLVM 14
coroutine lowering -> native object -> native bridge -> managed
adapter -> real CLR Task<int> awaited from generated code, canceled
inside the still-unreturned registration call (cancelinline), with before/ack-first regressions retained.

Every run gets its own log under step66/logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end. Pinned user-local LLVM 14 tools invoked by
absolute path with LD_LIBRARY_PATH exactly as recorded in the plan.
Cancel runs (mode=cancel) must exit 0 with RESULT=OK, the same frame
resumed exactly once after the ack, result=-987654322 outcomeKind=3
outcomeCode=32031 cancelFlag=1 bound to the observed terminal
Canceled status of the same task, no result extraction, no fault
extraction, no result=42, and the single handle release strictly
after the cancel extract; the fault regression (mode=fault on the
fault-fixture host) and the after success regression (mode=after on
the cancel host) run on the same canonical library; fastcompleted/
obtain controls exit 0 without the claim/cancel/fault paths; the
cancel predicate accepts cancel traces under cancel, fault under
fault and after under after, and rejects cross-mode traces and
controls; unsupported samples exit 1 with no output file. Exit 0 iff
every required run behaved as above.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step67"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_cancel_native.py"
PREDICATE = STEP + "/inlinecancel_predicate67.py"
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
CAPREPORT = BUILD + "/cancelawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
FAULT_HOST = BUILD + "/host-fault-out/FaultHost"
CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"
CANCELINLINE_HOST = BUILD + "/host-cancelinline-out/CancelInlineHost"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"
STEP29 = WT + "/.pdca/issue-104-105/rv1/step29"
STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"
STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"
STEP32 = WT + "/.pdca/issue-104-105/rv1/step32"
STEP64 = WT + "/.pdca/issue-104-105/rv1/step64"
STEP65 = WT + "/.pdca/issue-104-105/rv1/step65"
STEP66 = WT + "/.pdca/issue-104-105/rv1/step66"
FAULT_RESULT = "-987654321"
CANCEL_RESULT = "-987654322"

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

STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
}
STEP32_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "cancel_predicate32.py": "473a12053616e94883dea7f7af5d2dbc1a5061778124c928cbf86d776ebd65c9",
    "run_step32.py": "69ef395293aa03717b108d8f0100d76991b2fe34684730af1a6e3c9e9dbd2470",
    "verify_step32.py": "04b8c4866bcb2775bae30d63bf0f885fa22e0682d3a5de31a5629f3f6a7f4306",
}
STEP64_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step64.md": "db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5",
    "faultmig_predicate64.py": "c2160860bd2dec8f6bab51791b0b3f6fd6c61bbaab3973d04ba4d5847b863a98",
    "run_step64.py": "1931828cfed23ca9ee70ec83327a4ba824494ffebcbc8f9254d2603b5c7b565f",
    "verify_step64.py": "ddb187d7271dfad8e3df55bb166fa5f16f020fda7964566d0eec5441b5fcf157",
}
STEP65_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step65.md": "63c408641f868742e42297e0a3382002b21b168ce18b68edabf9bd7690b44155",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "205ccfc935ec80f4c6640725b688413f927d9f0319a4f8bbd5914d976b9f4ded",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "cancelmig_predicate65.py": "82dc4e9dfd5f80565fc09cc72b2a245ae232cccf35a277ad1eee8094d87f511b",
    "run_step65.py": "f74496bade22323acd4110d21de1fe56b1d6c64acec52d98d4b4b02c0530abdb",
    "verify_step65.py": "1b69ac7774e9560670d0e99a464d54c5b877f6103eaa75806025b5f87b581f84",
}
STEP66_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step66.md": "81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    "earlycancel_predicate66.py": "3f7c2aba6a864c8e4ff81a807f445de95658f39472132bda8b1dc346f69f7e49",
    "run_step66.py": "eaadfb3d0193df46f23e18b7c14366830f4521c5ff59e3bc587dc25f05935464",
    "verify_step66.py": "fed6a12bfd1741bc2cea337f12b4296fc0428b31c2c881728ec6ad444f595262",
}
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
inv = os.path.join(LOGS, "env-tool-identity.log")
with open(inv, "w", encoding="utf-8") as fh:
    fh.write(f"# tool/source identity recorded_utc={now()}\n")
    fh.write(f"LD_LIBRARY_PATH_for_llvm_tools={LD_PATH}\n")
    fh.write("note: extracted LLVM tools run with the LD_LIBRARY_PATH above "
             "(rpath caveat from plan-step67-boundary.md); own binaries use "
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
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step67-boundary.md')}\n")
    prov = WT + "/.pdca/issue-104-105/rv1/logs/provisioning-llvm14-userlocal.log"
    fh.write(f"provisioning_log_sha256={sha(prov) if os.path.isfile(prov) else 'MISSING'} "
             f"expected=99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070\n")
    for fn in sorted(os.listdir(SAMPLES)):
        p = os.path.join(SAMPLES, fn)
        fh.write(f"sample {fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for label, base, pins in [("step31-pin", STEP31, STEP31_PINS),
                              ("step30-pin", STEP30, STEP30_PINS),
                              ("step29-pin", STEP29, STEP29_PINS),
                              ("step28-pin", STEP28, STEP28_PINS),
                              ("step27-pin", STEP27, STEP27_PINS),
                              ("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS),
                               ("step32-pin", STEP32, STEP32_PINS),
                               ("step64-pin", STEP64, STEP64_PINS),
                               ("step65-pin", STEP65, STEP65_PINS),
                               ("step66-pin", STEP66, STEP66_PINS)]:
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
                ("fault", "fixture-fault"), ("cancel", "fixture-cancel"), ("cancelinline", "fixture-cancelinline")]:
    if dotnet_build(STEP + f"/{fx}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step67Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step67Inspector"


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
            for tag in ("completed", "pending", "fault", "cancel", "cancelinline")}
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
    for tag in ("completed", "pending", "fault", "cancel", "cancelinline"):
        fh.write(f"{tag}_fixture_blob={resolved[tag]}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local.\n")
    for tag in ("completed", "pending", "fault", "cancel", "cancelinline"):
        fh.write(f"resolved_{tag}={_identity(resolved[tag])}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "fault", "cancel", "cancelinline"))
    fh.write(f"all_resolved_equal={all_eq}\n")
    for tag in ("completed", "pending", "fault", "cancel", "cancelinline"):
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
if dotnet_build(STEP + "/host-cancel/CancelHost.csproj",
                BUILD + "/host-cancel-out", "build-host-cancel.log") != 0 \
        or not os.path.isfile(CANCEL_HOST):
    failures.append("build-host-cancel")
if dotnet_build(STEP + "/host-cancelinline/CancelInlineHost.csproj",
                BUILD + "/host-cancelinline-out", "build-host-cancelinline.log") != 0 \
        or not os.path.isfile(CANCELINLINE_HOST):
    failures.append("build-host-cancelinline")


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


def fault_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=fault", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_FAULTING_GATE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_FAULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])



def cancel_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancel", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def after_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=after", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_COMPLETING_GATE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_RESUME_OBSERVED",
        "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def cancelmig_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelmig", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_CANCEL_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def cancelbefore_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelbefore", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_CANCEL_REQUESTING_BEFORE_ACK",
        "CLR_CONTINUATION_ENTER", "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ",
        "CLR_CONTINUATION_DEFERRED", "HOST_CANCEL_GATE_DONE_BEFORE_ACK", "HOST_DEFERRED_OBSERVED_BEFORE_ACK",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6",
        "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def cancelinline_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=cancelinline", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "REGISTER_INLINE_GATE_BEFORE",
        "REGISTER_INLINE_GATE_DONE", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=4 ", "CLR_CONTINUATION_DEFERRED",
        "CONTINUATION_REGISTERED", "BRIDGE_EXIT op=register_continuation",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_DEFERRED_OBSERVED_INLINE",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=6 ",
        "CORO_PROBE_AFTER token=", "TASK_CANCEL_EXTRACT ",
        "RESUME_TRACE stage=2", "RESUME_TRACE stage=3", "HOST_ACK_RETURN",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------
LIB = BUILD + "/libcancelawait.so"
summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for label, seed, logname in [("seed7-run1", "7", "run-cancelinline-001.log"),
                                 ("seed7-run2", "7", "run-cancelinline-002.log"),
                                 ("seed0", "0", "run-cancelinline-seed0.log")]:
        rc, out, _ = run([CANCELINLINE_HOST, "cancelinline", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelinline run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelCode=32031 origin=2 inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=-2147483647 ack_result={CANCEL_RESULT} (pending at await-path selection -> same Task Canceled inside the still-unreturned registration call on thread A -> ExecuteSynchronously continuation nested inline on A calls native trampoline stage1/stage4 deferred before CONTINUATION_REGISTERED/BRIDGE_EXIT registration, no resume/extraction/release -> probe_before -> genuine suspend/ramp return taskState=Completed outcome=1 acked=0 -> HOST_DEFERRED_OBSERVED_INLINE -> ack stage11/stage6 origin=2 -> same frame resumes on A -> cancellation extracted on A exactly once -> native canceled)\n")
        rl = result_line_of(out)
        ok_order = cancelinline_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"cancelinline-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\bbeforeTid=(\d+)", rl)
        m_at = re.search(r"\bafterTid=(\d+)", rl)
        m_cx = re.search(r"\bcancelExtractOsTid=(\d+)", rl)
        m_cont = re.search(r"CLR_CONTINUATION_ENTER[^\n]*\bosTid=(\d+)", out)
        tids_ok = bool(m_bt and m_at and m_cx and m_cont and m_at.group(1) == m_bt.group(1) == m_cx.group(1) == m_cont.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=2" not in rl \
                or "inlineCancel=1" not in rl or "inlineAlready=1" not in rl or "inlineGateRet=1" not in rl \
                or "earlyCancel=0" not in rl or "deferredBeforeAck=0" not in rl \
                or "continuationResult=-2147483647" not in rl or f"ack_result={CANCEL_RESULT}" not in rl \
                or "loopDispatched=0" not in rl \
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0 \
                or out.count("REGISTER_INLINE_GATE_BEFORE") != 1 or out.count("REGISTER_INLINE_GATE_DONE") != 1 \
                or "taskCompletedBeforeGate=False" not in out or "taskStatusBeforeGate=WaitingForActivation" not in out \
                or "gateRet=1" not in out or "taskStatusAfterGate=Canceled" not in out \
                or "HOST_CANCEL_REQUESTING_BEFORE_ACK" in out or "HOST_CANCEL_GATE_DONE_BEFORE_ACK" in out \
                or "HOST_DEFERRED_OBSERVED_BEFORE_ACK" in out \
                or "CHECK_PASS inline continuation osTid=" not in out:
            failures.append(f"run-cancelinline-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-cancelbefore-001.log"),
                                 ("seed7-run2", "7", "run-cancelbefore-002.log"),
                                 ("seed0", "0", "run-cancelbefore-seed0.log")]:
        rc, out, _ = run([CANCEL_HOST, "cancelbefore", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelbefore run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelCode=32031 origin=2 earlyCancel=1 deferredBeforeAck=1 continuationResult=-2147483647 ack_result={CANCEL_RESULT} (ramp return -> same Task Canceled BEFORE ack -> continuation stage1/stage4 deferred, no resume/extraction/release -> ack stage11/stage6 origin=2 -> same frame resumes on A -> cancellation extracted on A exactly once -> native canceled)\n")
        rl = result_line_of(out)
        ok_order = cancelbefore_order_ok(out)
        ok_loop = "LOOP_PROGRESS" not in out
        summary.append((f"cancelbefore-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\bbeforeTid=(\d+)", rl)
        m_at = re.search(r"\bafterTid=(\d+)", rl)
        m_cx = re.search(r"\bcancelExtractOsTid=(\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_cx and m_at.group(1) == m_bt.group(1) == m_cx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=2" not in rl \
                or "earlyCancel=1" not in rl or "deferredBeforeAck=1" not in rl \
                or "continuationResult=-2147483647" not in rl or f"ack_result={CANCEL_RESULT}" not in rl \
                or "loopDispatched=0" not in rl \
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \
                or out.count("RESUME_TRACE stage=4 ") != 1 or out.count("RESUME_TRACE stage=5 ") != 0:
            failures.append(f"run-cancelbefore-{label}")
    for label, seed, logname in [("seed7-run1", "7", "run-cancelmig-001.log"),
                                 ("seed7-run2", "7", "run-cancelmig-002.log"),
                                 ("seed0", "0", "run-cancelmig-seed0.log")]:
        rc, out, _ = run([CANCEL_HOST, "cancelmig", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancelmig run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 cancelMig=1 origin=1 (probe_before TID A -> suspend return -> ack stage5 deferred -> loop Pending -> same Task Canceled after ack -> continuation on distinct B stage1/stage6 -> probe_after distinct B same frame A alive -> cancellation extracted on B exactly once)\n")
        rl = result_line_of(out)
        ok_order = cancelmig_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"cancelmig-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        m_bt = re.search(r"\bbeforeTid=(\d+)", rl)
        m_at = re.search(r"\bafterTid=(\d+)", rl)
        m_cx = re.search(r"\bcancelExtractOsTid=(\d+)", rl)
        tids_ok = bool(m_bt and m_at and m_cx and m_at.group(1) != m_bt.group(1) and m_at.group(1) == m_cx.group(1))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \
                or "cancelMig=1" not in rl \
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \
                or "aAliveAtAfter=1" not in rl or "aAliveAtContinuationEnter=1" not in rl or not tids_ok \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \
                or out.count("RESUME_TRACE stage=5 ") != 1 or out.count("RESUME_TRACE stage=4 ") != 0:
            failures.append(f"run-cancelmig-{label}")
    for label, seed in [("seed7-run1", "7"), ("seed7-run2", "7"),
                        ("seed0", "0"), ("seed10", "10")]:
        logname = {"seed7-run1": "run-cancel-001.log", "seed7-run2": "run-cancel-002.log",
                   "seed0": "run-cancel-seed0.log", "seed10": "run-cancel-seed10.log"}[label]
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed], logname, timeout=60,
                         env=ENV_DOTNET,
                         extra=f"canonical cancel run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 (ack proven before the cancellation request on the same task; terminal Canceled observed)")
        rl = result_line_of(out)
        ok_order = cancel_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"cancel-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out:
            failures.append(f"run-cancel-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([FAULT_HOST, "fault", LIB, seed],
                         f"run-faultreg-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"retained fault regression (fault-fixture host, same library) faultreg-{label} seed={seed} expected result={FAULT_RESULT} faultKind=2 faultCode=31031 outcomeKind=2 cancelFlag=0\n")
        rl = result_line_of(out)
        ok_order = fault_order_ok(out)
        summary.append((f"faultreg-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={FAULT_RESULT}" not in rl \
                or "faultKind=2" not in rl or "faultCode=31031" not in rl or "origin=1" not in rl \
                or "outcomeKind=2" not in rl or "cancelFlag=0" not in rl or "bridgeIsCanceled=1" not in rl \
                or "CHECK_FAIL" in out or not ok_order:
            failures.append(f"run-faultreg-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "after", LIB, seed],
                         f"run-after-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"success regression (same executable/library as cancel runs) after-{label} seed={seed} expected {expected} outcomeKind=0 cancelFlag=0\n")
        rl = result_line_of(out)
        ok_order = after_order_ok(out)
        summary.append((f"after-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "faultKind=0" not in rl or "outcomeKind=0" not in rl or "cancelFlag=0" not in rl \
                or "bridgeIsCanceled=1" not in rl or "origin=1" not in rl \
                or "CHECK_FAIL" in out or not ok_order:
            failures.append(f"run-after-{label}")
    rc, out, _ = run([COMPLETED_HOST, "fastcompleted", LIB, "7"],
                     "run-fastcompleted-001.log", timeout=60, env=ENV_DOTNET,
                     extra="completed fast-path control: same canonical lib, completed fixture, no registration/claim/fault-or-cancel query\n")
    rl = result_line_of(out)
    summary.append(("fastcompleted-seed7", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=42" not in rl or "bridgeRegister=0" not in rl \
            or "claim=0" not in rl or "CORO_PROBE" in out or "CHECK_FAIL" in out \
            or "TASK_CANCEL_EXTRACT" in out \
            or "fastcompleted faultKind/code/queries=0/0/0/0" not in out:
        failures.append("run-fastcompleted-001")
    rc, out, _ = run([CANCEL_HOST, "obtain", LIB],
                     "run-obtain-001.log", timeout=60, env=ENV_DOTNET,
                     extra="Task-only obtain control in same module (cancel fixture), no cancel/fault-path credit\n")
    rl = result_line_of(out)
    summary.append(("obtain", rc, rl, "CORO_PROBE_BEFORE" not in out and "TASK_FAULT" not in out and "TASK_CANCEL_EXTRACT" not in out, True))
    if rc != 0 or "RESULT=OK " not in (rl + " ") or "CORO_PROBE" in out or "CHECK_FAIL" in out \
            or "TASK_CANCEL_EXTRACT" in out:
        failures.append("run-obtain-001")

with open(os.path.join(LOGS, "inlinecancel-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical cancelinline (credited) + cancelbefore/cancelmig/cancel/faultreg/after-regression + fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: cancelinline order (credited, step 67) = TASK_QUERY_COMPLETED completed=False status=WaitingForActivation "
             "< BRIDGE_ENTER op=register_continuation < REGISTER_INLINE_GATE_BEFORE (taskCompletedBeforeGate=False) "
             "< same Task gate-cancelled (REGISTER_INLINE_GATE_DONE gateRet=1 taskStatusAfterGate=Canceled, thread A) "
             "< CLR_CONTINUATION_ENTER on A antecedentStatus=Canceled (same handle/taskId/token) < stage1/stage4 deferred "
             "(outcome=1 acked=0 claim=0 resume_count=0, trampoline DEFERRED, no extraction/release) "
             "< CONTINUATION_REGISTERED antecedentCompleted=True continuationEnterSoFar=1 < BRIDGE_EXIT op=register_continuation "
             "< CORO_PROBE_BEFORE on A (same frame/token) < genuine suspend/ramp return "
             "HOST_YIELD_OBSERVED taskState=Completed outcome=1 acked=0 < HOST_DEFERRED_OBSERVED_INLINE "
             "(inlineAlready=True, zero extraction) < HOST_YIELD_ACK stage11/stage6 origin=2 (single synchronized claim) "
             "< CORO_PROBE_AFTER on A same frame < TASK_CANCEL_EXTRACT on A (32031, exactly once) < single handle release "
             "< stage2/3 < HOST_ACK_RETURN ack_result=-987654322 < reprobe stage9 < destroys < token release "
             "< retired stage10 x2 < RESULT (inlineCancel=1 inlineAlready=1 inlineGateRet=1 earlyCancel=0 continuationResult=DEFERRED). "
             "cancelbefore regression (step 66) = ramp return Pending/0/0 then HOST_CANCEL_REQUESTING_BEFORE_ACK, continuation on pool B "
             "stage4 deferred, ack origin=2 resumes on A (earlyCancel=1 deferredBeforeAck=1); cancelmig/cancel ack-first regressions "
             "(steps 65/32) and faultreg/after run on the same library without inline credit; fastcompleted/obtain controls earn no credit. "
             "Inline TID proves registration ordering on thread A, not coroutine transfer/migration.\n")
print("inlinecancel-summary.log: written")

# --- cancel predicate receipts ----------------------------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("cancelinline-001", "cancelinline", "run-cancelinline-001.log", 0),
    ("cancelinline-seed0", "cancelinline", "run-cancelinline-seed0.log", 0),
    ("cancelinline-on-cancelbefore", "cancelinline", "run-cancelbefore-001.log", 1),
    ("cancelinline-on-cancel", "cancelinline", "run-cancel-001.log", 1),
    ("cancelinline-on-cancelmig", "cancelinline", "run-cancelmig-001.log", 1),
    ("cancelinline-on-after", "cancelinline", "run-after-seed7.log", 1),
    ("cancelinline-on-fastcompleted", "cancelinline", "run-fastcompleted-001.log", 1),
    ("cancelinline-on-obtain", "cancelinline", "run-obtain-001.log", 1),
    ("cancelbefore-on-cancelinline", "cancelbefore", "run-cancelinline-001.log", 1),
    ("cancel-on-cancelinline", "cancel", "run-cancelinline-001.log", 1),
    ("cancelmig-on-cancelinline", "cancelmig", "run-cancelinline-001.log", 1),
    ("fault-on-cancelinline", "fault", "run-cancelinline-001.log", 1),
    ("after-on-cancelinline", "after", "run-cancelinline-001.log", 1),
    ("cancelbefore-001", "cancelbefore", "run-cancelbefore-001.log", 0),
    ("cancelbefore-seed0", "cancelbefore", "run-cancelbefore-seed0.log", 0),
    ("cancelmig-001", "cancelmig", "run-cancelmig-001.log", 0),
    ("cancelmig-seed0", "cancelmig", "run-cancelmig-seed0.log", 0),
    ("cancel-001", "cancel", "run-cancel-001.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("cancel-on-after", "cancel", "run-after-seed7.log", 1),
    ("cancel-on-fault", "cancel", "run-faultreg-seed7.log", 1),
    ("fault-on-cancel", "fault", "run-cancel-001.log", 1),
    ("after-on-cancel", "after", "run-cancel-001.log", 1),
    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("cancel-on-obtain", "cancel", "run-obtain-001.log", 1),
    ("cancelmig-on-cancel", "cancelmig", "run-cancel-001.log", 1),
    ("cancelmig-on-fault", "cancelmig", "run-faultreg-seed7.log", 1),
    ("cancelmig-on-after", "cancelmig", "run-after-seed7.log", 1),
    ("cancelmig-on-fastcompleted", "cancelmig", "run-fastcompleted-001.log", 1),
    ("cancelmig-on-obtain", "cancelmig", "run-obtain-001.log", 1),
    ("cancel-on-cancelmig", "cancel", "run-cancelmig-001.log", 1),
    ("fault-on-cancelmig", "fault", "run-cancelmig-001.log", 1),
    ("after-on-cancelmig", "after", "run-cancelmig-001.log", 1),
    ("cancelbefore-on-cancel", "cancelbefore", "run-cancel-001.log", 1),
    ("cancel-on-cancelbefore", "cancel", "run-cancelbefore-001.log", 1),
    ("cancelmig-on-cancelbefore", "cancelmig", "run-cancelbefore-001.log", 1),
    ("cancelbefore-on-cancelmig", "cancelbefore", "run-cancelmig-001.log", 1),
    ("fault-on-cancelbefore", "fault", "run-cancelbefore-001.log", 1),
    ("after-on-cancelbefore", "after", "run-cancelbefore-001.log", 1),
    ("cancelbefore-on-after", "cancelbefore", "run-after-seed7.log", 1),
    ("cancelbefore-on-fastcompleted", "cancelbefore", "run-fastcompleted-001.log", 1),
    ("cancelbefore-on-obtain", "cancelbefore", "run-obtain-001.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"predicate mode={mode} trace={logname} expected_exit={expect_rc}\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-inlinecancel-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# cancel predicate receipts recorded_utc={now()}\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\n")
    fh.write("note: cancelinline traces accepted (exit 0) only under cancelinline (inline gate inside the unreturned registration, "
             "continuation nested on thread A before CONTINUATION_REGISTERED, stage4 deferred, origin=2, inlineCancel/inlineAlready binding); "
             "cancelbefore traces accepted only under cancelbefore (stage4 after ramp return + origin=2 + earlyCancel); "
             "cancelmig only under cancelmig; cancel only under cancel; fault only under fault; after only under after; "
             "all cross-mode traces (incl. inline rejecting before/ack-first traces and vice versa) and fastcompleted/obtain controls "
             "rejected (exit 1) -- the traces print result=-987654322/outcomeKind=3 (cancel family), result=-987654321/faultKind=2 and "
             "result=42 respectively, so acceptance cannot be an artifact of any single value alone.\n")
print("regression-inlinecancel-summary.log: written")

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


def sens_variant(name, source_text, mode):
    work_kolt = WORK + "/fast.kolt"
    with open(work_kolt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(source_text)
    ok = build_pend(work_kolt, WORK + "/fast.ll", WORK + "/fast-lowered.ll",
                    WORK + "/fast.o", WORK + "/libcancelawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([CANCELINLINE_HOST, mode, WORK + "/libcancelawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode in ("cancel", "cancelmig", "cancelbefore", "cancelinline") else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " ") or "CHECK_FAIL" in (out or ""):
        failures.append(f"sens-run-{name}")
    if mode in ("cancel", "cancelmig", "cancelbefore", "cancelinline") and f"result={CANCEL_RESULT}" not in (out or ""):
        failures.append(f"sens-run-{name}-cancel-result")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libcancelawait.so", "fast-capability.json"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "cancelinline")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libcancelawait.so; host <mode> <work>/libcancelawait.so 7 (same cancelinline host binary both variants). "
             "Only the function bodies of work/fast.kolt differ (Reader call + await "
             "vs const 35 / return 0); signatures, paths, bridge and host binary identical.\n")

    def grab(text, key):
        line = result_line_of(text)
        m = re.search(rf"\b{key}=([^\s]+)", line)
        return m.group(1) if m else "?"
    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')} "
             f"outcomeKind={grab(sens_call_out, 'outcomeKind')} outcomeCode={grab(sens_call_out, 'outcomeCode')} "
              f"cancelFlag={grab(sens_call_out, 'cancelFlag')} cancelMig={grab(sens_call_out, 'cancelMig')} cancelExtractOsTid={grab(sens_call_out, 'cancelExtractOsTid')} earlyCancel={grab(sens_call_out, 'earlyCancel')} deferredBeforeAck={grab(sens_call_out, 'deferredBeforeAck')} inlineCancel={grab(sens_call_out, 'inlineCancel')} inlineAlready={grab(sens_call_out, 'inlineAlready')} inlineGateRet={grab(sens_call_out, 'inlineGateRet')}\n")
    fh.write(f"nocall_variant invocations={grab(sens_nocall_out, 'invocations')} "
             f"bridgeRead={grab(sens_nocall_out, 'bridgeRead')} result={grab(sens_nocall_out, 'result')}\n")
    for name in ("call", "nocall"):
        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libcancelawait.so", "fast-capability.json"):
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
                     ("fixture_fault_dll", FIXTURE_DLL["fault"]), ("fixture_cancel_dll", FIXTURE_DLL["cancel"]),
                     ("fixture_cancelinline_dll", FIXTURE_DLL["cancelinline"]),
                     ("descriptor", DESCRIPTOR)]:
        fh.write(f"{label} sha256={sha(p) if os.path.isfile(p) else 'MISSING'} "
                 f"size={os.path.getsize(p) if os.path.isfile(p) else 0}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read() if os.path.isfile(DESCRIPTOR) else "")
    if os.path.isfile(CAPREPORT):
        fh.write("--- capability report (canonical) ---\n")
        fh.write(open(CAPREPORT, encoding="utf-8").read())
    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-fault-out",
                 "fixture-cancel-out", "fixture-cancelinline-out",
                 "host-completed-out", "host-fault-out", "host-cancel-out", "host-cancelinline-out", "inspector-out")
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
