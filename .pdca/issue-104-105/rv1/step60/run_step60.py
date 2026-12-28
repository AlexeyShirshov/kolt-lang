#!/usr/bin/env python3
"""Step 35 runner: actual .kolt (readValue + direct caller + obtainTask)
-> generated LLVM IR (accepted step-32/33 compiler segment byte-identical:
synchronized claim protocol + cancel/fault/success branches; the
generated @kolt_resume_token trampoline already refuses retired tokens
before any dereference) -> legacy LLVM 14 coroutine lowering -> native
object -> native bridge -> managed adapter -> real CLR Task<int>
awaited from generated code, with the step-35 forced-GC lifetime
interval (mode=gc: after the proven yield acknowledgement and pending
loop dispatches, loop-owner A allocates unreachable garbage and runs
one forced blocking compacting gen2 GC.Collect while the SAME task is
still WaitingForActivation; CollectionCount(2) must actually rise and
the same Task/rooted handle/suspended frames must be re-observed valid
after the returned collection and before the gate; only then the same
Task completes and the direct continuation resumes the same frame
exactly once -- checked independently by own_predicate60.py), retaining
the step-34 late-callback lifecycle as a regression.

Step 59 gc-own-resume runs (fixture-cancel, CancelHost, same canonical
library; compiler/bridge byte-identical to accepted step36): the
step36 own-resume ordering (teardown attempt entered before the gate,
same Task completes, actual CLR continuation acquires bridge ownership
OPEN->RESUME_HELD and holds inside the resumed frame) PLUS one forced
blocking compacting gen2 GC by loop-owner A strictly INSIDE the genuine
overlap: after OWN_RESUME_INSIDE_ENTER and the teardown close told
RESUME_HELD (ownershipState=1, continuationAfter=0, teardownReturned=0,
roots/frame/token valid at both snapshots), A allocates unreachable
garbage and GC.Collect(2, Forced, blocking, compacting) must actually
complete (CollectionCount(2) rises) before A releases the callback;
exactly one direct resume of the same frame then returns seed+35,
generated release HELD->DONE wakes teardown, teardown joins deferred,
and generic cleanup destroys/releases exactly once (checked
independently by own_predicate60.py receipts). Only this callback-wins
ordering is run; no teardown-wins-under-GC claim.

Step 60 gc-own-teardown runs (fixture-cancel, CancelHost, same canonical
library; compiler/bridge byte-identical to accepted step36/59): the
step36 own-teardown ordering (teardown attempt entered before the gate,
same Task completes, actual CLR continuation entered and held BEFORE the
trampoline) PLUS one forced blocking compacting gen2 GC by loop-owner A
strictly INSIDE the genuine overlap after the teardown close win:
OWNERSHIP_TEARDOWN_WON OPEN->TEARDOWN_CLOSED (ownershipState=2,
continuationEnter=1, continuationAfter=0, teardownReturned=0,
roots/frame/token valid, claim=0 at both snapshots), then A allocates
unreachable garbage and GC.Collect(2, Forced, blocking, compacting) must
actually complete (CollectionCount(2) rises) before any destroy/release;
only then A destroys/releases exactly once (per-resource last uses are
the GC retention snapshots; after token release only pointer-value
bridge queries remain and the CLOSED control record persists separately
from the freed token/frames) and releases the continuation, whose
trampoline entry is refused stage12 before any closed-state access: no
resume, no extraction, no second outcome, no repeat destroy, one
documented closure outcome result=none_closed (checked independently
by own_predicate60.py receipts). Only this teardown-wins ordering under
forced GC is run; no ABA/general-registry/arbitrary-GC-order claim.

Late runs (fixture-cancel, mode=late on the CancelHost executable, same
canonical library): after HOST_ACK_RETURN (acked=1) and three pending
loop dispatches, loop-owner A performs teardown while the SAME task is
still WaitingForActivation -- destroys the suspended child and parent
frames exactly once, releases the opaque token (bridge retired
registry snapshot separated from the freed token), releases the adapter
handle exactly once -- and ONLY THEN completes the same Task
(CompletePending(35)). The earlier registered continuation is actually
invoked on a CLR pool thread, passes the same token to the trampoline,
and is refused (stage 10, INT_MIN) before any access to destroyed
frame/state: no claim/resume, no extraction, no second outcome, no
repeat destroy (checked independently by own_predicate60.py).
Sequential cancel/fault/after/race regressions on the same library and
fastcompleted/obtain controls are preserved without late credit.
Unsupported samples exit 1 with no output file. Exit 0 iff every
required run behaved as above. Every run gets its own log under
step35/logs/ with argv/cwd/exit/stdout/stderr and UTC start/end; pinned
user-local LLVM 14 by absolute path with the recorded LD_LIBRARY_PATH.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step60"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_own_native.py"
PREDICATE = STEP + "/own_predicate60.py"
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
CAPREPORT = BUILD + "/ownawait-capability.json"
COMPLETED_HOST = BUILD + "/host-completed-out/MigrationCompletedHost"
FAULT_HOST = BUILD + "/host-fault-out/FaultHost"
CANCEL_HOST = BUILD + "/host-cancel-out/CancelHost"
RACE_HOST = BUILD + "/host-race-out/RaceHost"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP26 = WT + "/.pdca/issue-104-105/rv1/step26"
STEP27 = WT + "/.pdca/issue-104-105/rv1/step27"
STEP28 = WT + "/.pdca/issue-104-105/rv1/step28"
STEP29 = WT + "/.pdca/issue-104-105/rv1/step29"
STEP30 = WT + "/.pdca/issue-104-105/rv1/step30"
STEP36 = WT + "/.pdca/issue-104-105/rv1/step36"
STEP35 = WT + "/.pdca/issue-104-105/rv1/step35"
STEP34 = WT + "/.pdca/issue-104-105/rv1/step34"
STEP33 = WT + "/.pdca/issue-104-105/rv1/step33"
STEP32 = WT + "/.pdca/issue-104-105/rv1/step32"
STEP31 = WT + "/.pdca/issue-104-105/rv1/step31"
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

STEP36_PINS = {
    "compiler/kolt_own_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
    "observation-step36.md": "3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
    "bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
    "host/Program.cs": "1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP35_PINS = {
    "compiler/kolt_gc_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step35.md": "62ff445c5754751d68317855f22c729da25f1ea3488653d4dbe69dff3c8ed9a7",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP34_PINS = {
    "compiler/kolt_late_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step34.md": "2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP33_PINS = {
    "compiler/kolt_race_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step33.md": "ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873",
    "fixture-race/Reader.cs": "ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
}
STEP32_PINS = {
    "compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
    "observation-step32.md": "fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
    "bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
    "host/Program.cs": "057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
    "fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
STEP31_PINS = {
    "compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
    "observation-step31.md": "d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
    "bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
    "host/Program.cs": "042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
    "fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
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
             "(rpath caveat from plan-step60-boundary.md); own binaries use "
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
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step60-boundary.md')}\n")
    prov = WT + "/.pdca/issue-104-105/rv1/logs/provisioning-llvm14-userlocal.log"
    fh.write(f"provisioning_log_sha256={sha(prov) if os.path.isfile(prov) else 'MISSING'} "
             f"expected=99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070\n")
    for fn in sorted(os.listdir(SAMPLES)):
        p = os.path.join(SAMPLES, fn)
        fh.write(f"sample {fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for label, base, pins in [("step36-pin", STEP36, STEP36_PINS), ("step35-pin", STEP35, STEP35_PINS), ("step34-pin", STEP34, STEP34_PINS), ("step33-pin", STEP33, STEP33_PINS),
                              ("step32-pin", STEP32, STEP32_PINS),
                              ("step31-pin", STEP31, STEP31_PINS),
                              ("step30-pin", STEP30, STEP30_PINS),
                              ("step29-pin", STEP29, STEP29_PINS),
                              ("step28-pin", STEP28, STEP28_PINS),
                              ("step27-pin", STEP27, STEP27_PINS),
                              ("step26-pin", STEP26, STEP26_PINS),
                              ("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS)]:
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
                ("fault", "fixture-fault"), ("cancel", "fixture-cancel"), ("race", "fixture-race")]:
    if dotnet_build(STEP + f"/{fx}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step60Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step60Inspector"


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
            for tag in ("completed", "pending", "fault", "cancel", "race")}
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
    for tag in ("completed", "pending", "fault", "cancel", "race"):
        fh.write(f"{tag}_fixture_blob={resolved[tag]}\n")
    fh.write(f"step24_fixture_blob={resolved_step24}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local.\n")
    for tag in ("completed", "pending", "fault", "cancel", "race"):
        fh.write(f"resolved_{tag}={_identity(resolved[tag])}\n")
    fh.write(f"resolved_step24={_identity(resolved_step24)}\n")
    all_eq = all(_identity(resolved[t]) == _identity(resolved_step24)
                 for t in ("completed", "pending", "fault", "cancel", "race"))
    fh.write(f"all_resolved_equal={all_eq}\n")
    for tag in ("completed", "pending", "fault", "cancel", "race"):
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
if dotnet_build(STEP + "/host-race/RaceHost.csproj",
                BUILD + "/host-race-out", "build-host-race.log") != 0 \
        or not os.path.isfile(RACE_HOST):
    failures.append("build-host-race")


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


def own_resume_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=own-resume", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_HELD",
        "OWNERSHIP_TEARDOWN_WAIT_ENTER", "OWN_RESUME_INSIDE_RELEASED",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
        "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def gc_overlap_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=gc-own-resume", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWNERSHIP_RESUME_ACQUIRED",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_QUERY ", "OWN_RESUME_INSIDE_ENTER", "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_HELD",
        "OWN_TEARDOWN_CLOSE_RETURNED", "HOST_GCOVERLAP_OBSERVED", "HOST_GCOVERLAP_GARBAGE_ALLOCATED",
        "HOST_GCOVERLAP_FORCING", "HOST_GCOVERLAP_COLLECT_RETURNED", "HOST_GCOVERLAP_CONFIRMED",
        "OWN_RESUME_INSIDE_RELEASED",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
        "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "HOST_RELEASE_PROBE", "RESULT=", "SUPERVISOR_JOINED"])


def own_teardown_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=own-teardown", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
        "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
        "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
        "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
        "OWN_CALLBACK_ATTEMPT_RELEASED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
        "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"])


def gc_teardown_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=gc-own-teardown", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_OWN_BEGIN", "OWN_TEARDOWN_ATTEMPT_ENTER", "HOST_OWN_COMPLETING_GATE",
        "CLR_CONTINUATION_ENTER", "OWN_CALLBACK_ATTEMPT_ENTER",
        "OWN_TEARDOWN_CLOSE_CALLING", "OWNERSHIP_TEARDOWN_WON",
        "HOST_OWN_TEARDOWN_WON_OBSERVED", "HOST_GCTEARDOWN_OBSERVED", "HOST_GCTEARDOWN_GARBAGE_ALLOCATED",
        "HOST_GCTEARDOWN_FORCING", "HOST_GCTEARDOWN_COLLECT_RETURNED", "HOST_GCTEARDOWN_CONFIRMED",
        "HOST_OWN_DESTROY_CHILD", "HOST_OWN_DESTROY_PARENT",
        "HOST_OWN_TOKEN_RELEASE", "HOST_OWN_HANDLE_RELEASE", "HOST_OWN_TEARDOWN_COMPLETE",
        "OWN_CALLBACK_ATTEMPT_RELEASED", "OWN_CALLBACK_GC_OBSERVED", "OWNERSHIP_RESUME_REFUSED_CLOSED",
        "RESUME_TRACE stage=12 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_OUTCOME_WAIT", "HOST_OWN_OBSERVED", "HOST_GCTEARDOWN_OUTCOME", "RESULT=", "SUPERVISOR_JOINED"])


def _fld(line, key):
    import re as _re
    m = _re.search(rf"\b{_re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def race_success_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=race-success", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def race_cancel_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=race-cancel", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_RACE_REQUESTING", "CLR_CONTINUATION_ENTER",
        "RESUME_TRACE stage=1 ", "RESUME_TRACE stage=6", "CORO_PROBE_AFTER token=",
        "TASK_CANCEL_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
        "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",
        "HOST_TOKEN_RELEASE", "RESUME_TRACE stage=10", "HOST_RETIRED_PROBE",
        "RESULT=", "SUPERVISOR_JOINED"])


def late_order_ok(out):
    return _ordered(out, [
        "SUPERVISOR_START mode=late", "THREAD_A_ENTER", "HOST_A_TID_REGISTERED",
        "HOST_CALLING_GENERATED", "TASK_QUERY_COMPLETED handle=1 taskId=1 completed=False",
        "BRIDGE_ENTER op=register_continuation", "CONTINUATION_REGISTERED",
        "CORO_PROBE_BEFORE token=", "HOST_AFTER_YIELD_RETURN", "HOST_YIELD_OBSERVED",
        "HOST_YIELD_ACK", "RESUME_TRACE stage=11 ", "RESUME_TRACE stage=5",
        "HOST_ACK_RETURN", "LOOP_DISPATCH_EXECUTED item=1",
        "HOST_LATE_TEARDOWN_BEGIN", "HOST_LATE_DESTROY_CHILD", "HOST_LATE_DESTROY_PARENT",
        "HOST_LATE_TOKEN_RELEASE", "HOST_LATE_HANDLE_RELEASE", "HOST_LATE_TEARDOWN_COMPLETE",
        "HOST_LATE_COMPLETING_GATE", "CLR_CONTINUATION_ENTER", "CLR_CONTINUATION_IDENTITY",
        "RESUME_TRACE stage=10 ", "CLR_CONTINUATION_AFTER_TRAMPOLINE", "CLR_CONTINUATION_RETIRED",
        "HOST_LATE_OUTCOME_WAIT", "HOST_LATE_OBSERVED", "RESULT=", "SUPERVISOR_JOINED"])


# --- canonical cancel build + runs ----------------------------------------------
LIB = BUILD + "/libownawait.so"
summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "gc", LIB, seed],
                         f"run-gc-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"forced-GC lifetime run {label} seed={seed} mode=gc expected {expected} gcCompleted=1 gcGen2Delta>=1 (forced blocking compacting gen2 collection completes inside the suspension interval after HOST_ACK_RETURN + 3 pending loop dispatches, same Task still WaitingForActivation / rooted handle liveRoots=1 / frames not done in HOST_GC_COLLECT_RETURNED, only then HOST_GC_COMPLETING_GATE completes the same Task and the direct continuation resumes the same frame exactly once; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_order_ok(out)
        gc_ret_line = next((ln for ln in out.splitlines() if ln.startswith("HOST_GC_COLLECT_RETURNED")), "")
        gc_delta = _fld(gc_ret_line, "gen2Delta")
        try:
            gc_delta_ok = int(gc_delta) >= 1
        except (TypeError, ValueError):
            gc_delta_ok = False
        summary.append((f"gc-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "mode=gc" not in rl or "gcCompleted=1" not in rl or not gc_delta_ok \
                or _fld(rl, "gcGen2Delta") != gc_delta \
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("HOST_GC_BEGIN") != 1 or out.count("HOST_GC_FORCING") != 1 \
                or out.count("HOST_GC_COLLECT_RETURNED") != 1 or out.count("HOST_GC_COMPLETE_CONFIRMED") != 1 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \
                or out.count("TASK_RESULT_EXTRACT ") != 1 \
                or "taskStatusAfterGc=WaitingForActivation" not in gc_ret_line \
                or "sameTaskObject=True" not in gc_ret_line or "liveRoots=1" not in gc_ret_line \
                or "rootAllocated=True" not in gc_ret_line or "childDone=0" not in gc_ret_line \
                or "continuationEnter=0" not in gc_ret_line \
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \
                or not (out.find("HOST_GC_COLLECT_RETURNED") < out.find("HOST_GC_COMPLETING_GATE") < out.find("CLR_CONTINUATION_ENTER") < out.find("TASK_RESULT_EXTRACT ")):
            failures.append(f"run-gc-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "own-resume", LIB, seed],
                         f"run-own-resume-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"own-resume (callback wins) run {label} seed={seed} mode=own-resume expected {expected} ownTeardownRet=2 ownershipStateAfterResume=3 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches, teardown attempt thread entered before the gate; the same Task then completes and the actual CLR continuation acquires bridge ownership OPEN->RESUME_HELD and holds inside the resumed frame (OWN_RESUME_INSIDE) while the teardown close is told RESUME_HELD and waits on the bridge condition; exactly one direct resume of the same frame returns seed+35, generated release HELD->DONE wakes teardown, teardown joins deferred before loop-owner cleanup; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = own_resume_order_ok(out)
        own_begin = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        ident_line = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        summary.append((f"own-resume-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "mode=own-resume" not in rl or "ownTeardownRet=2" not in rl \
                or "ownTeardownJoined=True" not in rl or "ownershipStateAfterResume=3" not in rl \
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("OWNERSHIP_RESUME_ACQUIRED") != 1 or out.count("OWNERSHIP_TEARDOWN_HELD") != 1 \
                or out.count("OWNERSHIP_TEARDOWN_WAIT_ENTER") != 1 or out.count("OWNERSHIP_TEARDOWN_WAIT_RETURNED") != 1 \
                or out.count("OWNERSHIP_RESUME_RELEASED") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 0 \
                or out.count("RESUME_TRACE stage=12 ") != 0 or out.count("HOST_OWN_DESTROY_") != 0 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \
                or out.count("TASK_RESULT_EXTRACT ") != 1 \
                or "OWN_RESUME_INSIDE_ENTER" not in out or "OWN_TEARDOWN_ATTEMPT_ENTER" not in out \
                or _fld(ident_line, "antecedentTaskObjectId") != _fld(own_begin, "taskObjectId") \
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \
                or not (out.find("OWNERSHIP_RESUME_ACQUIRED") < out.find("OWNERSHIP_TEARDOWN_HELD") < out.find("OWNERSHIP_RESUME_RELEASED") < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED") < out.find("HOST_DESTROY_CHILD ")):
            failures.append(f"run-own-resume-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([CANCEL_HOST, "gc-own-resume", LIB, seed],
                         f"run-gc-own-resume-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"gc-own-resume (callback wins under forced GC) run {label} seed={seed} mode=gc-own-resume expected {expected} ownTeardownRet=2 ownershipStateAfterResume=3 gcCompleted=1 gcGen2Delta>=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches and teardown attempt entry, the same Task completes; the actual CLR continuation acquires OPEN->RESUME_HELD and holds inside the resumed frame (OWN_RESUME_INSIDE_ENTER) while teardown close is told RESUME_HELD and waits; loop-owner A then runs ONE forced blocking compacting gen2 GC inside this overlap (HOST_GCOVERLAP_* snapshots: ownershipState=1, continuationAfter=0, teardownReturned=0, liveRoots=1/rootAllocated=True, claim=1, frames not done) and CollectionCount(2) must actually rise before the callback is released; exactly one direct resume of the same frame returns seed+35, generated release HELD->DONE wakes teardown, teardown joins deferred, and only then loop-owner A performs the single deferred rooted-handle release (TASK_RELEASE_CALLBACK_DEFERRED during the resume segment kept the root live; HOST_GCOVERLAP_HANDLE_RELEASE after join) before destroying/releasing frame/token exactly once; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_overlap_order_ok(out)
        overlap_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_COLLECT_RETURNED")), "")
        deferred_ret = next((ln for ln in out.splitlines() if ln.startswith("TASK_RELEASE_CALLBACK_DEFERRED")), "")
        handle_rel = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_HANDLE_RELEASE")), "")
        overlap_delta = _fld(overlap_ret, "gen2Delta")
        try:
            overlap_delta_ok = int(overlap_delta) >= 1
        except (TypeError, ValueError):
            overlap_delta_ok = False
        summary.append((f"gc-own-resume-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "mode=gc-own-resume" not in rl or "ownTeardownRet=2" not in rl \
                or "ownTeardownJoined=True" not in rl or "ownershipStateAfterResume=3" not in rl \
                or "claim=1" not in rl or "resume_count=1" not in rl or "origin=1" not in rl \
                or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "retiredResume=-2147483648" not in rl or "resultExtracts=1" not in rl \
                or "gcCompleted=1" not in rl or not overlap_delta_ok \
                or _fld(rl, "gcGen2Delta") != overlap_delta \
                or _fld(rl, "gcGen2BeforeCollect") != _fld(overlap_ret, "gen2BeforeCollect") \
                or _fld(rl, "gcGen2AfterCollect") != _fld(overlap_ret, "gen2After") \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("HOST_GCOVERLAP_OBSERVED") != 1 or out.count("HOST_GCOVERLAP_GARBAGE_ALLOCATED") != 1 \
                or out.count("HOST_GCOVERLAP_FORCING") != 1 or out.count("HOST_GCOVERLAP_COLLECT_RETURNED") != 1 \
                or out.count("HOST_GCOVERLAP_CONFIRMED") != 1 \
                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("HOST_GC_BEGIN") != 0 \
                or out.count("TASK_RELEASE_CALLBACK_DEFERRED") != 1 or out.count("TASK_RELEASE_CALLBACK ") != 0 \
                or out.count("HOST_GCOVERLAP_HANDLE_RELEASE") != 1 \
                or "deferred=true" not in deferred_ret or "liveRoots=1" not in deferred_ret \
                or "releaseCount=0" not in deferred_ret or "bridge_release_callbacks=1" not in deferred_ret \
                or "first=1" not in handle_rel or "deferredCallbackSeen=1" not in handle_rel \
                or "joined=True" not in handle_rel or "continuationAfter=1" not in handle_rel \
                or "liveRoots=0" not in handle_rel or "releaseCount=1" not in handle_rel \
                or "releaseCount=1" not in rl \
                or out.count("OWNERSHIP_RESUME_ACQUIRED") != 1 or out.count("OWNERSHIP_TEARDOWN_HELD") != 1 \
                or out.count("OWNERSHIP_TEARDOWN_WAIT_ENTER") != 1 or out.count("OWNERSHIP_TEARDOWN_WAIT_RETURNED") != 1 \
                or out.count("OWNERSHIP_RESUME_RELEASED") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 0 \
                or out.count("RESUME_TRACE stage=12 ") != 0 or out.count("HOST_OWN_DESTROY_") != 0 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CORO_PROBE_AFTER ") != 1 \
                or out.count("TASK_RESULT_EXTRACT ") != 1 \
                or "ownershipState=1" not in overlap_ret or "teardownReturned=0" not in overlap_ret \
                or "continuationAfter=0" not in overlap_ret or "liveRoots=1" not in overlap_ret \
                or "rootAllocated=True" not in overlap_ret or "childDone=0" not in overlap_ret \
                or "claim=1" not in overlap_ret or "gcCompleted=1" not in overlap_ret \
                or "HOST_RELEASE_PROBE" not in out or "liveRoots=0" not in out \
                or not (out.find("OWN_RESUME_INSIDE_ENTER") < out.find("HOST_GCOVERLAP_OBSERVED") \
                        < out.find("HOST_GCOVERLAP_FORCING") < out.find("HOST_GCOVERLAP_COLLECT_RETURNED") \
                        < out.find("HOST_GCOVERLAP_CONFIRMED") < out.find("OWN_RESUME_INSIDE_RELEASED") \
                        < out.find("TASK_RESULT_EXTRACT ") \
                        and out.find("TASK_RELEASE_CALLBACK_DEFERRED") < out.find("OWNERSHIP_RESUME_RELEASED") \
                        < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED") < out.find("HOST_OWN_TEARDOWN_JOINED") \
                        < out.find("HOST_GCOVERLAP_HANDLE_RELEASE") < out.find("HOST_DESTROY_CHILD ")):
            failures.append(f"run-gc-own-resume-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "own-teardown", LIB, seed],
                         f"run-own-teardown-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"own-teardown (teardown wins) run {label} seed={seed} mode=own-teardown expected result=none_closed trampolineResult=-2147483648 claim=0 ownershipState=2 ownTeardownRet=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches, teardown attempt thread entered before the gate; the same Task then completes and the actual CLR continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER) while the teardown close wins OPEN->TEARDOWN_CLOSED in the bridge gate; loop owner A destroys/releases exactly once and only then releases the continuation, whose trampoline entry is refused stage12 before any freed-state access: no resume/second outcome/repeat destroy; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = own_teardown_order_ok(out)
        own_begin_td = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        ident_td = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        summary.append((f"own-teardown-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_closed" not in rl \
                or "trampolineResult=-2147483648" not in rl or "mode=own-teardown" not in rl or "claim=0" not in rl \
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl or "ownershipState=2" not in rl \
                or "ownTeardownRet=1" not in rl or "ownTeardownJoined=True" not in rl \
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("RESUME_TRACE stage=12 ") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 1 \
                or out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") != 1 or out.count("OWNERSHIP_RESUME_ACQUIRED") != 0 \
                or out.count("RESUME_TRACE stage=6") != 0 or out.count("RESUME_TRACE stage=1 ") != 0 \
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \
                or out.count("HOST_OWN_DESTROY_CHILD") != 1 or out.count("HOST_OWN_DESTROY_PARENT") != 1 \
                or out.count("HOST_DESTROY_CHILD ") != 0 or out.count("HOST_DESTROY_PARENT ") != 0 \
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \
                or "OWN_CALLBACK_ATTEMPT_ENTER" not in out or "OWN_RESUME_INSIDE" in out \
                or _fld(ident_td, "antecedentTaskObjectId") != _fld(own_begin_td, "taskObjectId") \
                or "antecedentStatus=RanToCompletion" not in out:
            failures.append(f"run-own-teardown-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "gc-own-teardown", LIB, seed],
                         f"run-gc-own-teardown-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"gc-own-teardown (teardown wins under forced GC) run {label} seed={seed} mode=gc-own-teardown expected result=none_closed trampolineResult=-2147483648 claim=0 ownershipState=2 ownTeardownRet=1 gcCompleted=1 gcGen2Delta>=1 (after HOST_ACK_RETURN acked=1 + 3 pending loop dispatches and teardown attempt entry, the same Task completes; the actual CLR continuation enters and holds before the trampoline (OWN_CALLBACK_ATTEMPT_ENTER) while the teardown close wins OPEN->TEARDOWN_CLOSED; loop-owner A then runs ONE forced blocking compacting gen2 GC inside this overlap (HOST_GCTEARDOWN_* snapshots: ownershipState=2, continuationEnter=1, continuationAfter=0, teardownReturned=0, liveRoots=1/rootAllocated=True, claim=0, frames not done) and CollectionCount(2) must actually rise before any destroy/release; only then A destroys/releases exactly once (per-resource last uses are the GC retention snapshots; after token release only pointer-value bridge queries remain and the CLOSED control record persists separately from the freed token/frames) and releases the continuation, whose trampoline entry is refused stage12 before any closed-state access: no resume/second outcome/repeat destroy, the actual callback delivery observing gcCompleted=1 at OWN_CALLBACK_GC_OBSERVED; checked independently by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = gc_teardown_order_ok(out)
        td_begin = next((ln for ln in out.splitlines() if ln.startswith("HOST_OWN_BEGIN")), "")
        td_ident = next((ln for ln in out.splitlines() if ln.startswith("CLR_CONTINUATION_IDENTITY")), "")
        td_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCTEARDOWN_COLLECT_RETURNED")), "")
        td_cbobs = next((ln for ln in out.splitlines() if ln.startswith("OWN_CALLBACK_GC_OBSERVED")), "")
        td_delta = _fld(td_ret, "gen2Delta")
        try:
            td_delta_ok = int(td_delta) >= 1
        except (TypeError, ValueError):
            td_delta_ok = False
        summary.append((f"gc-own-teardown-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_closed" not in rl \
                or "trampolineResult=-2147483648" not in rl or "mode=gc-own-teardown" not in rl or "claim=0" not in rl \
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl or "ownershipState=2" not in rl \
                or "ownTeardownRet=1" not in rl or "ownTeardownJoined=True" not in rl \
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \
                or "gcCompleted=1" not in rl or not td_delta_ok \
                or _fld(rl, "gcGen2Delta") != td_delta \
                or _fld(rl, "gcGen2BeforeCollect") != _fld(td_ret, "gen2BeforeCollect") \
                or _fld(rl, "gcGen2AfterCollect") != _fld(td_ret, "gen2After") \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("RESUME_TRACE stage=12 ") != 1 or out.count("OWNERSHIP_TEARDOWN_WON") != 1 \
                or out.count("OWNERSHIP_RESUME_REFUSED_CLOSED") != 1 or out.count("OWNERSHIP_RESUME_ACQUIRED") != 0 \
                or out.count("RESUME_TRACE stage=6") != 0 or out.count("RESUME_TRACE stage=1 ") != 0 \
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \
                or out.count("HOST_OWN_DESTROY_CHILD") != 1 or out.count("HOST_OWN_DESTROY_PARENT") != 1 \
                or out.count("HOST_DESTROY_CHILD ") != 0 or out.count("HOST_DESTROY_PARENT ") != 0 \
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \
                or out.count("HOST_GCTEARDOWN_OBSERVED") != 1 or out.count("HOST_GCTEARDOWN_GARBAGE_ALLOCATED") != 1 \
                or out.count("HOST_GCTEARDOWN_FORCING") != 1 or out.count("HOST_GCTEARDOWN_COLLECT_RETURNED") != 1 \
                or out.count("HOST_GCTEARDOWN_CONFIRMED") != 1 or out.count("HOST_GCTEARDOWN_OUTCOME") != 1 \
                or out.count("OWN_CALLBACK_GC_OBSERVED") != 1 \
                or out.count("HOST_GCOVERLAP_") != 0 or out.count("HOST_GC_BEGIN") != 0 \
                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("TASK_RELEASE_CALLBACK_DEFERRED") != 0 \
                or out.count("TASK_RELEASE_CALLBACK ") != 0 \
                or "ownershipState=2" not in td_ret or "teardownReturned=0" not in td_ret \
                or "continuationAfter=0" not in td_ret or "liveRoots=1" not in td_ret \
                or "rootAllocated=True" not in td_ret or "childDone=0" not in td_ret \
                or "claim=0" not in td_ret or "gcCompleted=1" not in td_ret \
                or "gcCompleted=1" not in td_cbobs or _fld(td_cbobs, "gcGen2Delta") != td_delta \
                or "teardownCompleteSignaled=True" not in td_cbobs \
                or "OWN_CALLBACK_ATTEMPT_ENTER" not in out or "OWN_RESUME_INSIDE" in out \
                or _fld(td_ident, "antecedentTaskObjectId") != _fld(td_begin, "taskObjectId") \
                or "antecedentStatus=RanToCompletion" not in out \
                or not (out.find("OWN_CALLBACK_ATTEMPT_ENTER") < out.find("OWNERSHIP_TEARDOWN_WON") \
                        < out.find("HOST_GCTEARDOWN_OBSERVED") < out.find("HOST_GCTEARDOWN_FORCING") \
                        < out.find("HOST_GCTEARDOWN_COLLECT_RETURNED") < out.find("HOST_GCTEARDOWN_CONFIRMED") \
                        < out.find("HOST_OWN_DESTROY_CHILD") < out.find("OWN_CALLBACK_ATTEMPT_RELEASED") \
                        < out.find("OWN_CALLBACK_GC_OBSERVED") < out.find("OWNERSHIP_RESUME_REFUSED_CLOSED")):
            failures.append(f"run-gc-own-teardown-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "late", LIB, seed],
                         f"run-late-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"late-callback run {label} seed={seed} mode=late expected result=none_retired trampolineResult=-2147483648 claim=0 destroys=2 (teardown destroys/releases while the same Task is still pending, only then the same Task completes and actually invokes the earlier continuation; stage10 refusal bound by own_predicate60.py receipts)")
        rl = result_line_of(out)
        ok_order = late_order_ok(out)
        summary.append((f"late-{label}", rc, rl, ok_order, loop_progress_pending(out)))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or "result=none_retired" not in rl \
                or "trampolineResult=-2147483648" not in rl or "mode=late" not in rl or "claim=0" not in rl \
                or "resume_count=0" not in rl or "destroys=2" not in rl or "tokenRelease=1/0" not in rl \
                or "handleRelease=1/0" not in rl or "retiredClaim=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeRelease=0" not in rl or "bridgeIsFaulted=0" not in rl \
                or "bridgeIsCanceled=0" not in rl or "sameTaskObject=True" not in rl \
                or "CHECK_FAIL" in out or "Unhandled exception" in out or not ok_order or not loop_progress_pending(out) \
                or out.count("RESUME_TRACE stage=10 ") != 1 or out.count("RESUME_TRACE stage=6") != 0 \
                or out.count("CORO_PROBE_AFTER ") != 0 or out.count("TASK_RESULT_EXTRACT") != 0 \
                or out.count("TASK_FAULT_EXTRACT") != 0 or out.count("TASK_CANCEL_EXTRACT") != 0 \
                or out.count("CLR_CONTINUATION_ENTER") != 1 or out.count("CLR_CONTINUATION_RETIRED") != 1 \
                or out.count("HOST_LATE_DESTROY_CHILD") != 1 or out.count("HOST_LATE_DESTROY_PARENT") != 1 \
                or "HOST_TRAMPOLINE_REPROBE" in out or "HOST_RETIRED_PROBE" in out \
                or "antecedentStatus=RanToCompletion" not in out:
            failures.append(f"run-late-{label}")
    for label, seed in [("seed7", "7"), ("seed0", "0")]:
        rc, out, _ = run([CANCEL_HOST, "cancel", LIB, seed],
                         f"run-cancel-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"sequential Step32 cancel regression (no race credit) cancel-{label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 origin=1 (ack proven before the cancellation request on the same task; terminal Canceled observed)")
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
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \
                or "RACE_ATTEMPT_ENTER" in out:
            failures.append(f"run-cancel-{label}")
    for label, seed, expected in [("seed7", "7", "result=42"), ("seed0", "0", "result=35")]:
        rc, out, _ = run([RACE_HOST, "race-success", LIB, seed],
                         f"run-race-success-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"race-success run {label} seed={seed} expected {expected} outcomeKind=0 cancelFlag=0 raceSuccessRet=1 raceCancelRet=0 (both attempts ENTER after ack on distinct OS threads; success wins; overlap seq predicate checked by late_predicate34 receipts)")
        rl = result_line_of(out)
        ok_order = race_success_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"race-success-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_RESULT_EXTRACT ") >= 0
                             and out.find("TASK_RESULT_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or expected not in rl \
                or "outcomeKind=0" not in rl or "cancelFlag=0" not in rl or "cancelCode=0" not in rl \
                or "raceSuccessRet=1" not in rl or "raceCancelRet=0" not in rl or "origin=1" not in rl \
                or "resultExtracts=1" not in rl or "cancelExtracts=0" not in rl or "faultExtracts=0" not in rl \
                or "bridgeResult=1" not in rl or "bridgeCancelCode=0" not in rl or "bridgeIsFaulted=1" not in rl \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_RESULT_EXTRACT ") != 1 or "TASK_CANCEL_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=RanToCompletion" not in out \
                or out.count("RACE_ATTEMPT_ENTER who=success") != 1 or out.count("RACE_ATTEMPT_ENTER who=cancel") != 1 \
                or out.count("RACE_SUCCESS_TRY_RETURN") != 1 or out.count("RACE_CANCEL_TRY_RETURN") != 1:
            failures.append(f"run-race-success-{label}")
    for label, seed in [("seed7", "7"), ("seed10", "10")]:
        rc, out, _ = run([RACE_HOST, "race-cancel", LIB, seed],
                         f"run-race-cancel-{label}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"race-cancel run {label} seed={seed} expected_result={CANCEL_RESULT} outcomeKind=3 outcomeCode=32031 cancelFlag=1 raceSuccessRet=0 raceCancelRet=1 (both attempts ENTER after ack on distinct OS threads; cancel wins; overlap seq predicate checked by late_predicate34 receipts)")
        rl = result_line_of(out)
        ok_order = race_cancel_order_ok(out)
        ok_loop = loop_progress_pending(out)
        summary.append((f"race-cancel-{label}", rc, rl, ok_order, ok_loop))
        rel_after_extract = (out.find("TASK_CANCEL_EXTRACT ") >= 0
                             and out.find("TASK_CANCEL_EXTRACT ") < out.find("BRIDGE_ENTER op=release "))
        if rc != 0 or "RESULT=OK " not in (rl + " ") or f"result={CANCEL_RESULT}" not in rl \
                or "outcomeKind=3" not in rl or "outcomeCode=32031" not in rl \
                or "cancelFlag=1" not in rl or "cancelCode=32031" not in rl or "origin=1" not in rl \
                or "raceSuccessRet=0" not in rl or "raceCancelRet=1" not in rl \
                or "cancelExtracts=1" not in rl or "faultExtracts=0" not in rl or "resultExtracts=0" not in rl \
                or "bridgeResult=0" not in rl or "bridgeCancelCode=1" not in rl or "bridgeIsFaulted=0" not in rl \
                or "CHECK_FAIL" in out or not ok_order or not ok_loop or not rel_after_extract \
                or out.count("TASK_CANCEL_EXTRACT ") != 1 or "TASK_RESULT_EXTRACT" in out \
                or "TASK_FAULT_EXTRACT" in out or "antecedentStatus=Canceled" not in out \
                or out.count("RACE_ATTEMPT_ENTER who=success") != 1 or out.count("RACE_ATTEMPT_ENTER who=cancel") != 1 \
                or out.count("RACE_SUCCESS_TRY_RETURN") != 1 or out.count("RACE_CANCEL_TRY_RETURN") != 1:
            failures.append(f"run-race-cancel-{label}")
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

with open(os.path.join(LOGS, "own-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical gc-own-teardown + gc-own-resume + gc + own-resume/teardown + late + cancel/faultreg/after/race-regression + fastcompleted/obtain runs recorded_utc={now()}\n")
    for label, rc, rl, ok_order, ok_loop in summary:
        fh.write(f"run={label} exit={rc} order_ok={ok_order} loop_pending_ok={ok_loop} {rl}\n")
    fh.write("note: gc runs (mode=gc, CancelHost) = HOST_ACK_RETURN acked=1 + 3 pending loop dispatches < HOST_GC_BEGIN (WaitingForActivation, acked=1, liveRoots=1, rootAllocated=True) < HOST_GC_GARBAGE_ALLOCATED < HOST_GC_FORCING (Forced blocking compacting gen2, still WaitingForActivation) < HOST_GC_COLLECT_RETURNED (gen2 CollectionCount strictly increased, taskStatusAfterGc=WaitingForActivation, sameTaskObject=True, liveRoots=1, rootAllocated=True, childDone=0/parentDone=0, tokenDone=0/claim=0, continuationEnter=0, bridgeRelease=0/bridgeResult=0 -- the collection actually completed inside the suspension interval BEFORE any gate/result/cleanup) < HOST_GC_COMPLETE_CONFIRMED gcCompleted=1 < HOST_GC_COMPLETING_GATE < same-Task CompletePending TrySetResult < CLR_CONTINUATION_ENTER (same token, RanToCompletion, sameAsGcSnapshot=True) < stage1/stage6 claim+resume of the SAME frame exactly once < CORO_PROBE_AFTER < TASK_RESULT_EXTRACT result=35 < tokenResult=seed+35 < HOST_TOKEN_RELEASE 1/0 + HOST_RETIRED_PROBE stage10 refusal + HOST_RELEASE_PROBE liveRoots=0/releaseCount=1 < RESULT mode=gc claim=1 resume_count=1 destroys=2 gcCompleted=1 gcGen2Delta>=1. HOST_GC_GATE_COMPLETED may print before or after pool ENTER (concurrent stdout); causal order gc-collect < gate-request < ENTER < extract is checked by indices. \n    late runs (mode=late, CancelHost) = accepted pending ordering (single is_completed completed=False, registration, probe_before, genuine suspension, ack stage11/stage5 -> HOST_ACK_RETURN acked=1 claim=0, 3 loop dispatches Pending claim=0) "
             "< HOST_LATE_TEARDOWN_BEGIN (WaitingForActivation, acked=1, outcome=0, claim=0, resumeCount=0, bridgeReleaseBefore=0) "
             "< HOST_LATE_DESTROY_CHILD/HOST_LATE_DESTROY_PARENT (destroyCountAfter=1/2, still WaitingForActivation, continuationEnter=0) "
             "< token release (bridge TOKEN_RELEASE ret=1, retiredClaim snapshot 0 separated in bridge registry) < handle release (liveRoots=0 releaseCount=1, fixture task still WaitingForActivation) "
             "< HOST_LATE_TEARDOWN_COMPLETE < HOST_LATE_COMPLETING_GATE < same-Task CompletePending TrySetResult "
             "< actual CLR_CONTINUATION_ENTER (same handle/taskId/token, antecedentStatus=RanToCompletion, antecedent identity = teardown snapshot Task object) "
             "< RESUME_TRACE stage10 entry=resume_token (retired refusal before any token/frame dereference) < CLR_CONTINUATION_AFTER_TRAMPOLINE trampoline_result=-2147483648 < CLR_CONTINUATION_RETIRED "
             "< HOST_LATE_OUTCOME_WAIT signaled=True < second token/handle release attempts ret=0 < HOST_LATE_OBSERVED (retiredClaim 0 before/after, destroys=2) < RESULT mode=late result=none_retired claim=0. "
             "No stage1/6/9, no probe_after, no result/fault/cancel extraction and no generated bridge release occur in late traces; HOST_LATE_GATE_COMPLETED may print before or after the pool continuation enter (completion call causally precedes entry; the request/teardown-before-entry indices are the credited ordering). "
             "gc-own-resume runs (mode=gc-own-resume, CancelHost) = own-resume ordering PLUS HOST_GCOVERLAP_OBSERVED (callbackInsideSignaled=True teardownWaitingSignaled=True teardownReturned=0 ownershipState=1 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True claim=1 resumeCount=1 frames not done, bridgeRelease=0 bridgeResult=0) < HOST_GCOVERLAP_GARBAGE_ALLOCATED < HOST_GCOVERLAP_FORCING (Forced blocking compacting gen2, still ownershipState=1/teardownReturned=0) < HOST_GCOVERLAP_COLLECT_RETURNED (gen2 CollectionCount strictly increased, gcCompleted=1, same retention snapshot -- the collection actually completed INSIDE the callback/teardown overlap, before OWN_RESUME_INSIDE_RELEASED and before TASK_RESULT_EXTRACT; not GC before the callback (continuationEnter=0 there), not GC after cleanup (roots released there), not two sequential attempts) < HOST_GCOVERLAP_CONFIRMED < released callback < exactly one claimed resume of the same frame returning seed+35 < generated HELD->DONE release (its release callback DEFERRED via TASK_RELEASE_CALLBACK_DEFERRED with liveRoots=1/releaseCount=0, corrective fix 1) < teardown joined deferred < HOST_GCOVERLAP_HANDLE_RELEASE (single actual rooted-handle release only after trampoline return and teardown join) < generic exactly-once frame/token cleanup < RESULT mode=gc-own-resume claim=1 resume_count=1 destroys=2 gcCompleted=1 gcGen2Delta>=1. Only the callback-wins ordering under forced GC is claimed for gc-own-resume. "
             "gc-own-teardown runs (mode=gc-own-teardown, CancelHost) = own-teardown ordering PLUS HOST_GCTEARDOWN_OBSERVED (teardownWonSignaled=True closeRet=1 teardownReturned=0 teardownAlive=True ownershipState=2 continuationEnter=1 continuationAfter=0 liveRoots=1 rootAllocated=True claim=0 resumeCount=0 frames not done, bridgeRelease=0 bridgeResult=0) < HOST_GCTEARDOWN_GARBAGE_ALLOCATED < HOST_GCTEARDOWN_FORCING (Forced blocking compacting gen2, still ownershipState=2/teardownReturned=0) < HOST_GCTEARDOWN_COLLECT_RETURNED (gen2 CollectionCount strictly increased, gcCompleted=1, same retention snapshot -- the collection actually completed INSIDE the callback/teardown overlap after the teardown close win and before destroys/callback delivery; not GC before the callback (continuationEnter=0 and no close win there), not GC after teardown completed (teardownReturned=1/joined and destroys done there), not two sequential attempts) < HOST_GCTEARDOWN_CONFIRMED < exactly-once destroys/releases < released callback (OWN_CALLBACK_GC_OBSERVED gcCompleted=1 on the callback thread) < OWNERSHIP_RESUME_REFUSED_CLOSED stage12 INT_MIN with no resume/extraction/second outcome < RESULT mode=gc-own-teardown result=none_closed claim=0 destroys=2 gcCompleted=1 gcGen2Delta>=1. Only the teardown-wins ordering under forced GC is claimed for gc-own-teardown. "
             "sequential cancel = retained step-32 ack->cancel (no late credit); race-success/race-cancel = retained step-33 overlapping attempts on fixture-race (no late credit); faultreg = retained step-31 ack->fault; after = sequential CompletePending success on CancelHost (live operations keep the direct CLR->native path); "
             "fastcompleted/obtain controls have no probes/fault-or-cancel queries and earn no late credit; no migration credit is claimed for any step-34 run.\n")
print("own-summary.log: written")

# --- race predicate receipts ----------------------------------------------------
regression_summary = []
for tag, mode, logname, expect_rc in [
    ("gc-seed7", "gc", "run-gc-seed7.log", 0),
    ("gc-seed0", "gc", "run-gc-seed0.log", 0),
    ("late-seed7", "late", "run-late-seed7.log", 0),
    ("late-seed0", "late", "run-late-seed0.log", 0),
    ("cancel-seed7", "cancel", "run-cancel-seed7.log", 0),
    ("faultreg-seed7", "fault", "run-faultreg-seed7.log", 0),
    ("after-seed7", "after", "run-after-seed7.log", 0),
    ("race-success-seed7", "race-success", "run-race-success-seed7.log", 0),
    ("race-cancel-seed7", "race-cancel", "run-race-cancel-seed7.log", 0),
    ("late-on-after", "late", "run-after-seed7.log", 1),
    ("late-on-cancel", "late", "run-cancel-seed7.log", 1),
    ("late-on-race-success", "late", "run-race-success-seed7.log", 1),
    ("after-on-late", "after", "run-late-seed7.log", 1),
    ("cancel-on-late", "cancel", "run-late-seed7.log", 1),
    ("fault-on-late", "fault", "run-late-seed7.log", 1),
    ("race-success-on-late", "race-success", "run-late-seed7.log", 1),
    ("cancel-on-fastcompleted", "cancel", "run-fastcompleted-001.log", 1),
    ("gc-on-after", "gc", "run-after-seed7.log", 1),
    ("after-on-gc", "after", "run-gc-seed7.log", 1),
    ("cancel-on-gc", "cancel", "run-gc-seed7.log", 1),
    ("fault-on-gc", "fault", "run-gc-seed7.log", 1),
    ("late-on-gc", "late", "run-gc-seed7.log", 1),
    ("own-resume-seed7", "own-resume", "run-own-resume-seed7.log", 0),
    ("own-resume-seed0", "own-resume", "run-own-resume-seed0.log", 0),
    ("own-teardown-seed7", "own-teardown", "run-own-teardown-seed7.log", 0),
    ("own-teardown-seed0", "own-teardown", "run-own-teardown-seed0.log", 0),
    ("gc-own-resume-seed7", "gc-own-resume", "run-gc-own-resume-seed7.log", 0),
    ("gc-own-resume-seed0", "gc-own-resume", "run-gc-own-resume-seed0.log", 0),
    ("gc-own-resume-on-own-resume", "gc-own-resume", "run-own-resume-seed7.log", 1),
    ("own-resume-on-gc-own-resume", "own-resume", "run-gc-own-resume-seed7.log", 1),
    ("gc-on-gc-own-resume", "gc", "run-gc-own-resume-seed7.log", 1),
    ("gc-own-resume-on-gc", "gc-own-resume", "run-gc-seed7.log", 1),
    ("gc-own-resume-on-after", "gc-own-resume", "run-after-seed7.log", 1),
    ("gc-own-resume-on-own-teardown", "gc-own-resume", "run-own-teardown-seed7.log", 1),
    ("gc-own-teardown-seed7", "gc-own-teardown", "run-gc-own-teardown-seed7.log", 0),
    ("gc-own-teardown-seed0", "gc-own-teardown", "run-gc-own-teardown-seed0.log", 0),
    ("gc-own-teardown-on-own-teardown", "gc-own-teardown", "run-own-teardown-seed7.log", 1),
    ("own-teardown-on-gc-own-teardown", "own-teardown", "run-gc-own-teardown-seed7.log", 1),
    ("gc-own-teardown-on-gc-own-resume", "gc-own-teardown", "run-gc-own-resume-seed7.log", 1),
    ("gc-own-resume-on-gc-own-teardown", "gc-own-resume", "run-gc-own-teardown-seed7.log", 1),
    ("gc-own-teardown-on-gc", "gc-own-teardown", "run-gc-seed7.log", 1),
    ("gc-own-teardown-on-after", "gc-own-teardown", "run-after-seed7.log", 1),
    ("own-resume-on-own-teardown", "own-resume", "run-own-teardown-seed7.log", 1),
    ("own-teardown-on-own-resume", "own-teardown", "run-own-resume-seed7.log", 1),
    ("own-teardown-on-late", "own-teardown", "run-late-seed7.log", 1),
    ("own-teardown-on-after", "own-teardown", "run-after-seed7.log", 1),
    ("after-on-own-teardown", "after", "run-own-teardown-seed7.log", 1),
    ("gc-on-own-resume", "gc", "run-own-resume-seed7.log", 1),
    ("own-resume-on-gc", "own-resume", "run-gc-seed7.log", 1),
    ("late-on-own-teardown", "late", "run-own-teardown-seed7.log", 1),
]:
    rc, out, _ = run(["python3", PREDICATE, mode, LOGS + "/" + logname],
                     f"regression-{tag}.log", timeout=60,
                     extra=f"race predicate mode={mode} trace={logname} expected_exit={expect_rc}\n")
    line = (out or "").strip().splitlines()[0] if (out or "").strip() else ""
    regression_summary.append((tag, mode, logname, rc, expect_rc, line))
    if rc != expect_rc:
        failures.append(f"predicate-{tag}")
with open(os.path.join(LOGS, "regression-own-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# gc predicate receipts recorded_utc={now()}\n")
    for tag, mode, logname, rc, expect_rc, line in regression_summary:
        fh.write(f"case={tag} mode={mode} trace={logname} exit={rc} expected_exit={expect_rc} {line}\n")
    fh.write("note: gc traces accepted (exit 0) under mode=gc only, requiring HOST_GC_BEGIN/FORCING/COLLECT_RETURNED/COMPLETE_CONFIRMED each exactly once with gen2 CollectionCount strictly increasing inside the suspension interval (task still WaitingForActivation, same Task object, liveRoots=1/rootAllocated=True, frames not done, continuationEnter=0) strictly before HOST_GC_COMPLETING_GATE < CLR_CONTINUATION_ENTER (same token, sameAsGcSnapshot=True) < exactly one claimed resume of the same frame and result extraction, plus exactly-once cleanup (destroys=2, tokenRelease=1/0, retired refusal, liveRoots=0 before exit); gc traces rejected under after/cancel/fault/late, and after/late/cancel/race traces rejected under gc; late traces accepted (exit 0) under mode=late only, requiring teardown-before-completion indices, exactly one actual CLR_CONTINUATION_ENTER bound to the same handle/taskId/token and antecedent Task object, exactly one stage10 resume_token retired trace, zero stage1/6/9/probe_after/extractions and zero manual reprobe markers; "
             "sequential cancel/fault/after and race-success/race-cancel traces accepted only under their own modes; cross-mode traces (late on live traces, live modes on the late trace) and the fastcompleted control rejected (exit 1) -- late acceptance therefore cannot be an artifact of a single outcome value, of a manual trampoline probe, or of the mere absence of a callback; gc-own-resume traces accepted (exit 0) under mode=gc-own-resume only, requiring the step36 own-resume overlap evidence PLUS HOST_GCOVERLAP_OBSERVED/FORCING/COLLECT_RETURNED/CONFIRMED each exactly once with gen2 CollectionCount strictly increasing between the two overlap snapshots (ownershipState=1, callback inside the frame, teardown waiting/not returned, roots/frame/token valid) strictly between OWN_RESUME_INSIDE_ENTER and OWN_RESUME_INSIDE_RELEASED < TASK_RESULT_EXTRACT, with RESULT gc fields bound to the observed delta; own-resume/gc/after/own-teardown traces rejected under gc-own-resume and gc-own-resume traces rejected under own-resume/gc -- acceptance therefore cannot be an artifact of the step35 pre-completion GC interval, the step36 no-GC overlap, or a collection outside the overlap; gc-own-teardown traces accepted (exit 0) under mode=gc-own-teardown only, requiring the step36 own-teardown refusal evidence PLUS exactly-once HOST_GCTEARDOWN_OBSERVED/GARBAGE_ALLOCATED/FORCING/COLLECT_RETURNED/CONFIRMED with a gen2 CollectionCount rise between the two teardown-wins snapshots (ownershipState=2, callback entered/held before the trampoline, teardown not returned, claim never granted) strictly between OWNERSHIP_TEARDOWN_WON and HOST_OWN_DESTROY_CHILD, and OWN_CALLBACK_GC_OBSERVED gcCompleted=1 strictly between the callback release and OWNERSHIP_RESUME_REFUSED_CLOSED, with RESULT gc fields bound to the observed delta; own-teardown/gc-own-resume/gc/after traces rejected under gc-own-teardown and gc-own-teardown traces rejected under own-teardown/gc-own-resume -- acceptance therefore cannot be an artifact of the step36 no-GC teardown win, the step59 callback-wins GC interval, a GC before the callback entered, or a GC after teardown completed.\n")
print("regression-own-summary.log: written")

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
                    WORK + "/fast.o", WORK + "/libownawait.so", f"sens-{name}",
                    metadata=DESCRIPTOR, capreport=WORK + "/fast-capability.json")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([CANCEL_HOST, mode, WORK + "/libownawait.so", "7"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode == "cancel" else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " ") or "CHECK_FAIL" in (out or ""):
        failures.append(f"sens-run-{name}")
    if mode == "cancel" and f"result={CANCEL_RESULT}" not in (out or ""):
        failures.append(f"sens-run-{name}-cancel-result")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libownawait.so", "fast-capability.json"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "cancel")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/fast.kolt <work>/fast.ll "
             "--metadata <descriptor> --capability-report <work>/fast-capability.json; "
             "opt verify + legacy coro lowering <work>/fast.ll -> <work>/fast-lowered.ll; llc -> <work>/fast.o; gcc bridge.c <work>/fast.o -> "
             "<work>/libownawait.so; host <mode> <work>/libownawait.so 7 (same cancel-fixture host binary both variants). "
             "Only the function bodies of work/fast.kolt differ (Reader call + await "
             "vs const 35 / return 0); signatures, paths, bridge and host binary identical.\n")

    def grab(text, key):
        line = result_line_of(text)
        m = re.search(rf"\b{key}=([^\s]+)", line)
        return m.group(1) if m else "?"
    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeRead={grab(sens_call_out, 'bridgeRead')} result={grab(sens_call_out, 'result')} "
             f"outcomeKind={grab(sens_call_out, 'outcomeKind')} outcomeCode={grab(sens_call_out, 'outcomeCode')} "
             f"cancelFlag={grab(sens_call_out, 'cancelFlag')}\n")
    fh.write(f"nocall_variant invocations={grab(sens_nocall_out, 'invocations')} "
             f"bridgeRead={grab(sens_nocall_out, 'bridgeRead')} result={grab(sens_nocall_out, 'result')}\n")
    for name in ("call", "nocall"):
        for fn in ("fast.kolt", "fast.ll", "fast-lowered.ll", "fast.o", "libownawait.so", "fast-capability.json"):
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
                     ("descriptor", DESCRIPTOR)]:
        fh.write(f"{label} sha256={sha(p) if os.path.isfile(p) else 'MISSING'} "
                 f"size={os.path.getsize(p) if os.path.isfile(p) else 0}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read() if os.path.isfile(DESCRIPTOR) else "")
    if os.path.isfile(CAPREPORT):
        fh.write("--- capability report (canonical) ---\n")
        fh.write(open(CAPREPORT, encoding="utf-8").read())
    skip_dirs = ("fixture-completed-out", "fixture-pending-out", "fixture-fault-out",
                 "host-completed-out", "host-fault-out", "host-cancel-out", "inspector-out")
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
