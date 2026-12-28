#!/usr/bin/env python3
"""Step 56 runner: rebuild the Step 55 two-channel async library in
step56/build from byte-identical compiler/bridge/sample sources, build
the gate-parameterised handoff hosts, and run one verification series:
before/inline x payloads -2147483647 (seed -2147483640, gate -7) and
-2147483648 (seed -2147483648, gate 0), plus after/fastcompleted/obtain
preservation controls on the same library. Each run gets its own log
under logs/ with argv/cwd/exit/stdout/stderr and UTC start/end; pinned
user-local LLVM 14 by absolute path with recorded LD_LIBRARY_PATH.
Exit 0 iff all required runs behave as recorded."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step56"
STEP55 = WT + "/.pdca/issue-104-105/rv1/step55"
STEP39 = WT + "/.pdca/issue-104-105/rv1/step39"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_async_outcome.py"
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
CAPREPORT = BUILD + "/async-capability.json"
LIB = BUILD + "/libasyncoutcome.so"
BEFORE_HOST = BUILD + "/host-before-out/HandoffBeforeHost"
INLINE_HOST = BUILD + "/host-inline-out/HandoffInlineHost"
COMPLETED_HOST = BUILD + "/host-completed-out/HandoffCompletedHost"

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
    ("env-opt-version.log", [OPT, "--version"], ENV_LLVM),
    ("env-llc-version.log", [LLC, "--version"], ENV_LLVM),
    ("env-llvm-config-version.log", [LLVM_BIN + "/llvm-config", "--version"], ENV_LLVM),
    ("env-gcc-version.log", [GCC, "--version"], None),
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

PINS = [
    (STEP55 + "/compiler/kolt_async_outcome.py", "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf", "step55-compiler"),
    (STEP55 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step55-bridge"),
    (STEP55 + "/observation-step55.md", "5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d", "step55-observation"),
    (STEP55 + "/samples/migrationawait.kolt", "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4", "step55-sample"),
    (STEP55 + "/fixture-pending/Reader.cs", "534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91", "step55-fixture-pending"),
    (STEP55 + "/fixture-completed/Reader.cs", "7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3", "step55-fixture-completed"),
    (STEP55 + "/inspector/Program.cs", "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb", "step55-inspector"),
    (STEP55 + "/evidence-round1/fixture-inline/Reader.cs", "f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27", "step55-fixture-inline"),
    (STEP55 + "/evidence-round1/host-handoff/Program.cs", "bd6249c48fc800cf126f31c1a07fe01b81ea65ff86ce576546a780c7c3558caa", "step55-round1-hosthandoff"),
    (STEP55 + "/build/libasyncoutcome.so", "c424b4a9cd1a99d328cdca66c4d774d2fc261032e4f7d18a30a9ed4b0a96199a", "step55-lib"),
    (STEP39 + "/bridge/bridge.c", "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383", "step39-bridge"),
    (STEP39 + "/observation-step39.md", "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0", "step39-observation"),
]
with open(os.path.join(LOGS, "predecessor-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# predecessor pins recorded_utc={now()}\n")
    for p, want, label in PINS:
        got = sha(p) if os.path.isfile(p) else "MISSING"
        ok = got == want
        fh.write(f"{label} path={p} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"pin-{label}")
    for rel in ("compiler/kolt_async_outcome.py", "bridge/bridge.c", "samples/migrationawait.kolt",
                "fixture-pending/Reader.cs", "fixture-inline/Reader.cs", "fixture-completed/Reader.cs",
                "inspector/Program.cs"):
        p56 = os.path.join(STEP, rel)
        src = None
        for p, want, label in PINS:
            if p.endswith(rel):
                src = p
                break
        same = os.path.isfile(p56) and src and sha(p56) == sha(src)
        fh.write(f"step56-copy-{rel} sha256={sha(p56) if os.path.isfile(p56) else 'MISSING'} byte_identical_to_predecessor={same}\n")
        if not same:
            failures.append(f"step56copy-{rel}")


def dotnet_build(proj, outdir, logname):
    return run([DOTNET, "build", proj, "-c", "Release", "-o", outdir,
                "--nologo", "-v", "q"], logname, timeout=300, env=ENV_DOTNET)[0]


FIXTURE_DLL = {}
for tag in ("pending", "inline", "completed"):
    if dotnet_build(STEP + f"/fixture-{tag}/InteropProbe.csproj",
                    BUILD + f"/fixture-{tag}-out", f"build-fixture-{tag}.log") != 0:
        failures.append(f"build-fixture-{tag}")
    dll = BUILD + f"/fixture-{tag}-out/InteropProbe.dll"
    FIXTURE_DLL[tag] = dll
    if not os.path.isfile(dll):
        failures.append(f"fixture-{tag}-dll-missing")

if dotnet_build(STEP + "/inspector/Step56Inspector.csproj",
                BUILD + "/inspector-out", "build-inspector.log") != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step56Inspector"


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
            for tag in ("pending", "inline", "completed")}


def _identity(r):
    return (r[1], r[3], r[4], r[5]) if r else None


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

with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# metadata blob compare recorded_utc={now()}\n")
    for tag in ("pending", "inline", "completed"):
        fh.write(f"{tag}_fixture_blob={resolved[tag]}\n")
    fh.write("note: identity is the RESOLVED TypeRef (kind/name/namespace/generic-arg); "
             "the raw coded index byte is assembly-local.\n")
    for tag in ("pending", "inline", "completed"):
        fh.write(f"resolved_{tag}={_identity(resolved[tag])}\n")
    all_eq = (_identity(resolved["pending"]) == _identity(resolved["completed"])
              == _identity(resolved["inline"]))
    fh.write(f"all_resolved_equal={all_eq}\n")
    for tag in ("pending", "inline", "completed"):
        p = FIXTURE_DLL[tag]
        fh.write(f"{tag}_dll_sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
EXPECTED_IDENTITY = (1, "Task`1", "System.Threading.Tasks", "08")
if not all_eq or _identity(resolved["completed"]) != EXPECTED_IDENTITY:
    failures.append("metadata-resolved-identity-mismatch")

if dotnet_build(STEP + "/host-before/HandoffBeforeHost.csproj",
                BUILD + "/host-before-out", "build-host-before.log") != 0 \
        or not os.path.isfile(BEFORE_HOST):
    failures.append("build-host-before")
if dotnet_build(STEP + "/host-inline/HandoffInlineHost.csproj",
                BUILD + "/host-inline-out", "build-host-inline.log") != 0 \
        or not os.path.isfile(INLINE_HOST):
    failures.append("build-host-inline")
if dotnet_build(STEP + "/host-completed/HandoffCompletedHost.csproj",
                BUILD + "/host-completed-out", "build-host-completed.log") != 0 \
        or not os.path.isfile(COMPLETED_HOST):
    failures.append("build-host-completed")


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
    rc, _, _ = run([LLVM_OBJDUMP, "-d", obj], f"objdump-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-{tag}")
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-shared", "-fPIC", BRIDGE, obj, "-o", lib],
                   f"link-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(lib):
        failures.append(f"link-{tag}")
        return False
    rc, _, _ = run([LLVM_NM, "-D", lib], f"nm-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"nm-lib-{tag}")
    rc, _, _ = run([LLVM_OBJDUMP, "-d", lib], f"objdump-lib-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"objdump-lib-{tag}")
    return ok


def result_line_of(out):
    for ln in (out or "").splitlines():
        if ln.startswith("RESULT="):
            return ln
    return ""


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


def line_of(out, prefix):
    return next((ln for ln in (out or "").splitlines() if ln.startswith(prefix)), "")


def idx_of(out, marker):
    return (out or "").find(marker)


def target_problems(out, mode, seed, gate):
    problems = []
    expected = seed + gate
    rl = result_line_of(out)
    if not rl.startswith("RESULT=OK ") or fld(rl, "mode") != mode:
        problems.append(f"result line mode/ok: {rl[:200]}")
    for key, want in [("result", str(expected)), ("seed", str(seed)), ("gateValue", str(gate)),
                      ("claim", "1"), ("resume_count", "1"), ("origin", "2"),
                      ("ack_outcome", "0"), ("ack_payload", str(expected)),
                      ("cont_outcome", "1"), ("cont_payload", "0"),
                      ("destroys", "2"), ("tokenRelease", "1/0"),
                      ("retiredResumeOutcome", "2"), ("retiredResume", "0"),
                      ("retiredAck", "2"), ("retiredAckPayload", "0"),
                      ("continuationEnter", "1"), ("invocations", "1"),
                      ("bridgeRegister", "1"), ("bridgeRead", "1"),
                      ("bridgeIsCompleted", "1"), ("bridgeResult", "1"),
                      ("bridgeRelease", "1"), ("retiredClaim", "1"),
                      ("probeBeforeSeq", "1"), ("probeAfterSeq", "1")]:
        if fld(rl, key) != want:
            problems.append(f"RESULT {key}={fld(rl, key)} expected {want}")
    if (out or "").count("CLR_CONTINUATION_ENTER ") != 1:
        problems.append("continuation enter count != 1")
    if (out or "").count("TASK_RESULT_EXTRACT ") != 1:
        problems.append("extract count != 1")
    ex = line_of(out, "TASK_RESULT_EXTRACT ")
    if fld(ex, "result") != str(gate):
        problems.append(f"extract != gate {gate}: {ex[:180]}")
    if fld(ex, "completed_before_extract") != "True":
        problems.append(f"extract before completed: {ex[:180]}")
    st4 = line_of(out, "RESUME_TRACE stage=4 ")
    if not st4 or fld(st4, "outcome") != "1" or fld(st4, "acked") != "0" or fld(st4, "claim") != "0" or fld(st4, "resume_count") != "0":
        problems.append(f"stage4 deferred fields: {st4[:220]}")
    if "RESUME_TRACE stage=5 " in out:
        problems.append("unexpected stage=5 deferred-ack trace")
    st6 = line_of(out, "RESUME_TRACE stage=6 ")
    if not st6 or fld(st6, "claim") != "1" or fld(st6, "origin") != "2" or fld(st6, "resume_count") != "1" or fld(st6, "acked") != "1":
        problems.append(f"stage6 claim fields: {st6[:220]}")
    st2 = line_of(out, "RESUME_TRACE stage=2 ")
    if not st2 or fld(st2, "result") != str(expected) or fld(st2, "origin") != "2" or fld(st2, "claim") != "1":
        problems.append(f"stage2 fields: {st2[:240]} expected result={expected}")
    if (out or "").count("RESUME_TRACE stage=13 ") != 2:
        problems.append(f"stage13 count={(out or '').count('RESUME_TRACE stage=13 ')} expected 2")
    rp = line_of(out, "HOST_RETIRED_PROBE ")
    if fld(rp, "resume_outcome") != "2" or fld(rp, "resume_result") != "0" or fld(rp, "ack_result") != "2" or fld(rp, "ack_payload") != "0" \
            or fld(rp, "retired_claim_before") != "1" or fld(rp, "retired_claim_after") != "1":
        problems.append(f"retired probe fields: {rp[:220]}")
    ack_line = line_of(out, "HOST_ACK_RETURN ")
    if fld(ack_line, "ack_outcome") != "0" or fld(ack_line, "ack_payload") != str(expected) or fld(ack_line, "origin") != "2":
        problems.append(f"ack line fields: {ack_line[:220]}")
    # same handle/task/token linkage across yield, continuation, ack
    yld = line_of(out, "HOST_YIELD_OBSERVED ")
    cont = line_of(out, "CLR_CONTINUATION_ENTER ")
    for key in ("handle", "taskId", "token"):
        if not fld(yld, key) or fld(yld, key) != fld(cont, key):
            problems.append(f"identity {key} mismatch yield/cont: {fld(yld, key)}/{fld(cont, key)}")
    for key in ("handle", "token"):
        if fld(yld, key) != fld(ack_line, key):
            problems.append(f"identity {key} mismatch yield/ack: {fld(yld, key)}/{fld(ack_line, key)} (ack line carries handle/token, not taskId)")
    # same generated frame before/after
    pa = line_of(out, "CORO_PROBE_AFTER_OBSERVED ")
    if fld(pa, "beforeSeq") != "1" or fld(pa, "afterSeq") != "1" or fld(pa, "child") != fld(pa, "tokenChildNow"):
        problems.append(f"probe_after frame/seq: {pa[:220]}")
    if fld(yld, "child") != fld(pa, "child"):
        problems.append(f"child frame differs yield vs after: {fld(yld, 'child')}/{fld(pa, 'child')}")
    # claim ordering inside ack: stage6 -> extract -> stage2 -> HOST_ACK_RETURN print
    order = [idx_of(out, "RESUME_TRACE stage=6 "), idx_of(out, "TASK_RESULT_EXTRACT "),
             idx_of(out, "RESUME_TRACE stage=2 "), idx_of(out, "HOST_ACK_RETURN ")]
    if not (0 <= order[0] < order[1] < order[2] < order[3]):
        problems.append(f"claim ordering stage6<extract<stage2<ackReturn idx={order}")
    # pending branch selected (not fast path): first isCompleted query is False
    q = line_of(out, "TASK_QUERY_COMPLETED ")
    if fld(q, "completed") != "False":
        problems.append(f"first task query not pending: {q[:180]}")
    # thread A identity
    ta = line_of(out, "THREAD_A_ENTER ")
    a_tid = fld(ta, "osTid")
    cont_tid = fld(cont, "osTid")
    if mode == "inline":
        if fld(yld, "taskState") != "Completed" or fld(yld, "outcome") != "1" or fld(yld, "acked") != "0" or fld(yld, "claim") != "0":
            problems.append(f"inline yield fields: {yld[:240]}")
        gb = line_of(out, "REGISTER_INLINE_GATE_BEFORE ")
        gd = line_of(out, "REGISTER_INLINE_GATE_DONE ")
        if fld(gb, "taskCompletedBeforeGate") != "False" or fld(gb, "gateValue") != str(gate):
            problems.append(f"inline gate before: {gb[:200]}")
        if fld(gd, "gateRet") != "1" or fld(gd, "taskCompletedAfterGate") != "True" or fld(gd, "gateValue") != str(gate):
            problems.append(f"inline gate done: {gd[:200]}")
        if fld(gb, "osTid") != a_tid or fld(gd, "osTid") != a_tid or cont_tid != a_tid:
            problems.append(f"inline tids gate/cont/A: {fld(gb, 'osTid')}/{fld(gd, 'osTid')}/{cont_tid}/{a_tid}")
        if fld(gb, "handle") != fld(cont, "handle") or fld(gb, "token") != fld(cont, "token"):
            problems.append("inline gate/continuation identity mismatch")
        reg = line_of(out, "CONTINUATION_REGISTERED ")
        if fld(reg, "continuationEnterSoFar") != "1" or fld(reg, "antecedentCompleted") != "True":
            problems.append(f"inline registered fields: {reg[:200]}")
        seq = [idx_of(out, "TASK_QUERY_COMPLETED "), idx_of(out, "REGISTER_INLINE_GATE_BEFORE "),
               idx_of(out, "REGISTER_INLINE_GATE_DONE "), idx_of(out, "CLR_CONTINUATION_ENTER "),
               idx_of(out, "RESUME_TRACE stage=4 "), idx_of(out, "CONTINUATION_REGISTERED "),
               idx_of(out, "HOST_YIELD_OBSERVED "), idx_of(out, "HOST_DEFERRED_OBSERVED "),
               idx_of(out, "RESUME_TRACE stage=6 ")]
        if not all(x >= 0 for x in seq) or seq != sorted(seq):
            problems.append(f"inline ordering query<gate<cont<stage4<registered<yield<deferred<stage6 idx={seq}")
        dfr = line_of(out, "HOST_DEFERRED_OBSERVED ")
        if fld(dfr, "inlineAlready") != "True" or fld(dfr, "outcome") != "1" or fld(dfr, "acked") != "0":
            problems.append(f"inline deferred fields: {dfr[:220]}")
    else:  # before
        if fld(yld, "taskState") != "Pending" or fld(yld, "outcome") != "0" or fld(yld, "acked") != "0" or fld(yld, "claim") != "0":
            problems.append(f"before yield fields: {yld[:240]}")
        gate_line = line_of(out, "HOST_GATE_COMPLETED_BEFORE_ACK ")
        if fld(gate_line, "gateValue") != str(gate) or fld(gate_line, "completeRet") != "1" \
                or fld(gate_line, "taskState") != "Completed" or fld(gate_line, "acked") != "0":
            problems.append(f"before gate fields: {gate_line[:220]}")
        if fld(gate_line, "osTid") != a_tid:
            problems.append(f"before gate tid != A: {fld(gate_line, 'osTid')}/{a_tid}")
        if not cont_tid or cont_tid == a_tid:
            problems.append(f"before continuation tid should be pool != A: cont={cont_tid} A={a_tid}")
        dfr = line_of(out, "HOST_DEFERRED_OBSERVED ")
        if fld(dfr, "outcome") != "1" or fld(dfr, "acked") != "0" or fld(dfr, "claim") != "0" \
                or fld(dfr, "continuationOutcome") != "1" or fld(dfr, "continuationResult") != "0":
            problems.append(f"before deferred fields: {dfr[:240]}")
        seq = [idx_of(out, "HOST_YIELD_OBSERVED "), idx_of(out, "HOST_COMPLETING_GATE_BEFORE_ACK "),
               idx_of(out, "HOST_GATE_COMPLETED_BEFORE_ACK "), idx_of(out, "CLR_CONTINUATION_ENTER "),
               idx_of(out, "RESUME_TRACE stage=4 "), idx_of(out, "HOST_DEFERRED_OBSERVED "),
               idx_of(out, "HOST_YIELD_ACK "), idx_of(out, "RESUME_TRACE stage=6 ")]
        if not all(x >= 0 for x in seq) or seq != sorted(seq):
            problems.append(f"before ordering yield<gate<cont<stage4<deferred<ack<stage6 idx={seq}")
    return problems


summary = []
if not build_pend(SAMPLES + "/migrationawait.kolt", BUILD + "/migrationawait.ll",
                  BUILD + "/migrationawait-lowered.ll", BUILD + "/migrationawait.o",
                  LIB, "migrationawait", capreport=CAPREPORT):
    failures.append("canonical-build")
else:
    summary.append((f"pre-ir-sha256={sha(BUILD + '/migrationawait.ll')}", 0, "recorded", True))
    summary.append((f"lowered-ir-sha256={sha(BUILD + '/migrationawait-lowered.ll')}", 0, "recorded", True))
    summary.append((f"lib-sha256={sha(LIB)}", 0, "recorded", True))

    targets = [
        ("before", -2147483640, -7, BEFORE_HOST, "run-before-minus2147483647.log"),
        ("before", -2147483648, 0, BEFORE_HOST, "run-before-minus2147483648.log"),
        ("inline", -2147483640, -7, INLINE_HOST, "run-inline-minus2147483647.log"),
        ("inline", -2147483648, 0, INLINE_HOST, "run-inline-minus2147483648.log"),
    ]
    for mode, seed, gate, host, logname in targets:
        exp = seed + gate
        if mode == "before":
            extra = (f"step56 target before: real pending Task, gate CompletePending({gate}) after registration "
                     f"but before yield ack (seed {seed} saved in frame); CLR continuation on pool thread publishes "
                     f"outcome and defers via native trampoline stage=4 outcome=1 dummy without resuming active frame; "
                     f"after confirmed yield ack claims exactly once (origin=2), resume segment extracts Task result "
                     f"{gate} and publishes payload {exp} outcome=0 to native caller; exactly-once cleanup, retired outcome=2")
        else:
            extra = (f"step56 target inline: Task initially observed pending by generated code (TASK_QUERY completed=False), "
                     f"gate CompletePending({gate}) inside still-unreturned registration callback on thread A (seed {seed}); "
                     f"ExecuteSynchronously continuation runs inline during ContinueWith before CONTINUATION_REGISTERED and "
                     f"before coro.suspend stage=4 outcome=1 dummy without resuming active coroutine; after genuine yield "
                     f"ack claims exactly once (origin=2), extracts {gate}, publishes payload {exp} outcome=0; exactly-once cleanup, retired outcome=2")
        rc, out, err = run([host, mode, LIB, str(seed), str(gate)], logname, timeout=60,
                           env=ENV_DOTNET, extra=extra)
        rl = result_line_of(out)
        problems = target_problems(out, mode, seed, gate)
        ok = (rc == 0 and rl.startswith("RESULT=OK ")
              and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == ""
              and not problems)
        summary.append((f"{mode}-seed{seed}-gate{gate}", rc, rl + (f" problems={problems[:3]}" if problems else ""), ok))
        if not ok:
            failures.append(f"run-{logname}")
            for p in problems[:6]:
                print(f"  problem {logname}: {p}")

    # preservation controls on the same library
    rc, out, err = run([BEFORE_HOST, "after", LIB, "7", "35"], "run-after-seed7-gate35.log",
                       timeout=60, env=ENV_DOTNET,
                       extra="step56 preservation after control: ack deferred (outcome=1 dummy) before gate 35, continuation success payload 42 outcome=0, exactly one claim origin=1, retired outcome=2")
    rl = result_line_of(out)
    ok = (rc == 0 and rl.startswith("RESULT=OK ") and fld(rl, "mode") == "after"
          and fld(rl, "result") == "42" and fld(rl, "seed") == "7" and fld(rl, "gateValue") == "35"
          and fld(rl, "ack_outcome") == "1" and fld(rl, "ack_payload") == "0"
          and fld(rl, "cont_outcome") == "0" and fld(rl, "cont_payload") == "42"
          and fld(rl, "claim") == "1" and fld(rl, "origin") == "1" and fld(rl, "resume_count") == "1"
          and fld(rl, "retiredResumeOutcome") == "2"
          and "RESUME_TRACE stage=5 " in out and "CHECK_FAIL" not in out and err == "")
    summary.append(("after-seed7-gate35", rc, rl, ok))
    if not ok:
        failures.append("run-after-seed7-gate35")

    rc, out, err = run([COMPLETED_HOST, "fastcompleted", LIB, "7"], "run-fastcompleted-seed7.log",
                       timeout=60, env=ENV_DOTNET,
                       extra="step56 preservation fastcompleted control: already-completed Task (35), no registration/claim, result 42, bridgeRegister=0 claim=0, retired outcome=2")
    rl = result_line_of(out)
    ok = (rc == 0 and rl.startswith("RESULT=OK ") and fld(rl, "mode") == "fastcompleted"
          and fld(rl, "result") == "42" and fld(rl, "seed") == "7"
          and fld(rl, "bridgeRegister") == "0" and fld(rl, "claim") == "0"
          and fld(rl, "retiredResumeOutcome") == "2" and fld(rl, "retiredResume") == "0"
          and fld(rl, "retiredAck") == "2"
          and "CLR_CONTINUATION_ENTER" not in out and "CHECK_FAIL" not in out and err == "")
    summary.append(("fastcompleted-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-fastcompleted-seed7")

    rc, out, err = run([BEFORE_HOST, "obtain", LIB], "run-obtain-001.log",
                       timeout=60, env=ENV_DOTNET,
                       extra="step56 preservation Task-only obtain control: read_async only, no query/extract/token")
    rl = result_line_of(out)
    ok = (rc == 0 and rl.startswith("RESULT=OK ") and fld(rl, "mode") == "obtain"
          and fld(rl, "invocations") == "1" and fld(rl, "bridgeRead") == "1"
          and "CHECK_FAIL" not in out and "Unhandled exception" not in out and err == "")
    summary.append(("obtain", rc, rl, ok))
    if not ok:
        failures.append("run-obtain-001")

    with open(os.path.join(LOGS, "summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step56 summary recorded_utc={now()}\n")
        for name, rc, rl, ok in summary:
            fh.write(f"{name} exit={rc} ok={ok} result_line={rl}\n")
        fh.write(f"lib_sha256={sha(LIB) if os.path.isfile(LIB) else 'MISSING'}\n")
        fh.write(f"step55_lib_sha256={sha(STEP55 + '/build/libasyncoutcome.so')}\n")
        fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
        fh.write(f"compiler_sha256={sha(COMPILER)}\n")
        fh.write(f"host_handoff_sha256={sha(STEP + '/host-handoff/Program.cs')}\n")

    probes = []
    for pth in (BUILD + "/migrationawait-tampered.ll", BUILD + "/migrationawait-nometadata.ll"):
        if os.path.isfile(pth):
            os.remove(pth)
    rc, out, err = run(["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                        BUILD + "/migrationawait-tampered.ll", "--metadata",
                        BUILD + "/metadata-descriptor-TAMPERED.json"],
                       "compile-tampered-metadata.log", timeout=60)
    probes.append(("tampered-descriptor", rc, "unsupported" in err or "mismatch" in err,
                   os.path.exists(BUILD + "/migrationawait-tampered.ll")))
    rc, out, err = run(["python3", COMPILER, SAMPLES + "/migrationawait.kolt",
                        BUILD + "/migrationawait-nometadata.ll"],
                       "compile-no-metadata.log", timeout=60)
    probes.append(("no-descriptor", rc, "unsupported" in err or "metadata" in err,
                   os.path.exists(BUILD + "/migrationawait-nometadata.ll")))
    with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step56 binding probes recorded_utc={now()}\n")
        for name, rc, has_diag, exists_after in probes:
            fh.write(f"{name} exit={rc} diag={has_diag} output_exists_after={exists_after}\n")
            if rc == 0 or not has_diag or exists_after:
                failures.append(f"probe-{name}")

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
