#!/usr/bin/env python3
"""Step 26 runner: actual .kolt -> generated LLVM IR -> native object ->
native bridge -> managed adapter -> real Reader.ReadAsync() body.

Every run gets its own log under step26/logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end. Pinned user-local LLVM 14 tools are invoked by
absolute path with LD_LIBRARY_PATH set exactly as recorded in the plan.
Supported paths must exit 0 with the expected structured host events;
unsupported samples and binding failures must exit 1 with an
'unsupported' diagnostic and no output file.

Exit 0 iff every required run behaved as above.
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
STEP = WT + "/.pdca/issue-104-105/rv1/step26"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
SAMPLES = STEP + "/samples"
COMPILER = STEP + "/compiler/kolt_task_native.py"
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
HOST_EXE = BUILD + "/host-out/TaskOnlyHost"
STEP25 = WT + "/.pdca/issue-104-105/rv1/step25"
STEP24 = WT + "/.pdca/issue-104-105/rv1/step24"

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
    ("env-git-status.log", ["git", "status", "--porcelain"], None),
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

# Step 25 / Step 24 preservation pins (hash-checked read-only here).
STEP25_PINS = {
    "compiler/kolt_native.py": "55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
    "observation-step25.md": "9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
    "samples/v1-compute.kolt": "c1d563afb23305e40ef1b4f0c2c57f48676a2f00913da3461cfd8ef2ff223626",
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
             "(rpath caveat from plan-step26-boundary.md); own binaries use "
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
    fh.write(f"plan_sha256={sha(WT + '/.pdca/issue-104-105/rv1/plan-step26-boundary.md')}\n")
    for fn in sorted(os.listdir(SAMPLES)):
        p = os.path.join(SAMPLES, fn)
        fh.write(f"sample {fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
    for label, base, pins in [("step25-pin", STEP25, STEP25_PINS),
                              ("step24-pin", STEP24, STEP24_PINS)]:
        for rel, expected in pins.items():
            p = os.path.join(base, rel)
            actual = sha(p) if os.path.isfile(p) else "MISSING"
            ok = actual == expected
            fh.write(f"{label} {rel} sha256={actual} expected={expected} match={ok}\n")
            if not ok:
                failures.append(f"{label}-{rel}")
print("env-tool-identity.log: written")

# --- .NET builds: pending fixture, inspector, host -------------------------
rc, _, _ = run([DOTNET, "build", STEP + "/fixture-pending/InteropProbe.csproj",
                "-c", "Release", "-o", BUILD + "/fixture-out", "-v", "q", "--nologo"],
               "build-fixture-pending.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-fixture-pending")
FIXTURE_DLL = BUILD + "/fixture-out/InteropProbe.dll"
if not os.path.isfile(FIXTURE_DLL):
    failures.append("fixture-dll-missing")

rc, _, _ = run([DOTNET, "build", STEP + "/inspector/Step26Inspector.csproj",
                "-c", "Release", "-o", BUILD + "/inspector-out", "-v", "q", "--nologo"],
               "build-inspector.log", timeout=300, env=ENV_DOTNET)
if rc != 0:
    failures.append("build-inspector")
INSPECTOR_EXE = BUILD + "/inspector-out/Step26Inspector"

def resolve_blob(out):
    """Resolve signature blob -> (blob, coded_kind, row, ref_name,
    ref_namespace, generic_arg_hex) using the inspector TypeRef rows."""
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


blob_pending = None
resolved_pending = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL], "metadata-inspector-pending.log",
                     timeout=120, env=ENV_DOTNET)
    if rc != 0:
        failures.append("metadata-inspector-pending")
    resolved_pending = resolve_blob(out)
    if resolved_pending:
        blob_pending, kind, row, ref_name, ref_ns, gen_arg = resolved_pending
    descriptor = {
        "assemblyName": "InteropProbe",
        "type": "InteropProbe.Reader",
        "method": "ReadAsync",
        "isStatic": True,
        "genericParameterCount": 0,
        "signatureBlobHex": blob_pending,
        "returnCodedKind": kind if resolved_pending else None,
        "returnTypeRefRow": row if resolved_pending else None,
        "returnTypeRefName": ref_name if resolved_pending else None,
        "returnTypeRefNamespace": ref_ns if resolved_pending else None,
        "returnGenericArgElementType": gen_arg if resolved_pending else None,
    }
    with open(DESCRIPTOR, "w", encoding="utf-8") as fh:
        json.dump(descriptor, fh, indent=2, sort_keys=True)
        fh.write("\n")
    tampered = dict(descriptor)
    if blob_pending:
        # flip the generic-argument element type byte 08 -> 09
        tampered["signatureBlobHex"] = blob_pending[:12] + "09" + blob_pending[14:]
        tampered["returnGenericArgElementType"] = "09"
    with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
        json.dump(tampered, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"metadata-descriptor.json written blob={blob_pending} resolved={resolved_pending}")

step24_dll = STEP24 + "/fixture/out/InteropProbe.dll"
blob_step24 = None
resolved_step24 = None
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(step24_dll):
    rc, out, _ = run([INSPECTOR_EXE, step24_dll], "metadata-inspector-step24.log",
                     timeout=120, env=ENV_DOTNET)
    if rc != 0:
        failures.append("metadata-inspector-step24")
    resolved_step24 = resolve_blob(out)
    if resolved_step24:
        blob_step24 = resolved_step24[0]
else:
    failures.append("step24-dll-or-inspector-missing")
with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# metadata blob compare recorded_utc={now()}\n")
    fh.write(f"pending_fixture_blob={blob_pending} resolved={resolved_pending}\n")
    fh.write(f"step24_fixture_blob={blob_step24} resolved={resolved_step24}\n")
    fh.write("note: raw blobs differ only in the coded TypeDefOrRef index byte "
             "(assembly-local TypeRef row: step24 row 14 = 0x39, pending row 15 = 0x3d, "
             "because the pending fixture references additional types). Identity is the "
             "resolved TypeRef, compared below.\n")
    fh.write(f"resolved_identity_equal="
             f"{(resolved_pending[1], resolved_pending[3], resolved_pending[4], resolved_pending[5]) == (resolved_step24[1], resolved_step24[3], resolved_step24[4], resolved_step24[5]) if resolved_pending and resolved_step24 else False} "
             f"(kind/name/namespace/generic-arg; row differs 15 vs 14 as noted)\n")
    fh.write(f"pending_dll_sha256={sha(FIXTURE_DLL) if os.path.isfile(FIXTURE_DLL) else 'MISSING'}\n")
    fh.write(f"step24_dll_sha256={sha(step24_dll) if os.path.isfile(step24_dll) else 'MISSING'}\n")
def _resolved_identity(r):
    return (r[1], r[3], r[4], r[5]) if r else None
if (_resolved_identity(resolved_pending) != (1, "Task`1", "System.Threading.Tasks", "08")
        or _resolved_identity(resolved_step24) != _resolved_identity(resolved_pending)):
    failures.append("metadata-resolved-identity-mismatch")

rc, _, _ = run([DOTNET, "build", STEP + "/host/TaskOnlyHost.csproj",
                "-c", "Release", "-o", BUILD + "/host-out", "-v", "q", "--nologo"],
               "build-host.log", timeout=300, env=ENV_DOTNET)
if rc != 0 or not os.path.isfile(HOST_EXE):
    failures.append("build-host")

# --- canonical task build ---------------------------------------------------
def build_task(src, ll, obj, lib, tag, metadata=DESCRIPTOR, timeout=120):
    ok = True
    argv = ["python3", COMPILER, src, ll]
    if metadata is not None:
        argv += ["--metadata", metadata]
    rc, _, _ = run(argv, f"compile-{tag}.log", timeout=timeout)
    if rc != 0 or not os.path.isfile(ll):
        failures.append(f"compile-{tag}")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll],
                   f"opt-verify-{tag}.log", env=ENV_LLVM, timeout=timeout)
    if rc != 0:
        failures.append(f"opt-verify-{tag}")
        ok = False
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", ll, "-o", obj], f"llc-{tag}.log", env=ENV_LLVM, timeout=timeout)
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


task_summary = []
if not build_task(SAMPLES + "/obtain-task.kolt", BUILD + "/obtain-task.ll",
                  BUILD + "/obtain-task.o", BUILD + "/libtask.so", "obtain-task"):
    failures.append("canonical-build")
else:
    for i in (1, 2, 3):
        rc, out, _ = run([HOST_EXE, "call", BUILD + "/libtask.so"],
                         f"run-task-{i:03d}.log", timeout=60, env=ENV_DOTNET,
                         extra=f"canonical call run {i} of 3\n")
        result_line = ""
        for ln in out.splitlines():
            if ln.startswith("RESULT="):
                result_line = ln
        task_summary.append((i, rc, result_line))
        if rc != 0 or "RESULT=OK " not in (result_line + " "):
            failures.append(f"run-task-{i:03d}")

with open(os.path.join(LOGS, "task-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# canonical task runs recorded_utc={now()}\n")
    for i, rc, result_line in task_summary:
        fh.write(f"run={i} exit={rc} {result_line}\n")
print("task-summary.log: written")

# --- same-path body sensitivity ---------------------------------------------
SENS = STEP + "/sensitivity"
WORK = SENS + "/work"
PRES = SENS + "/preserved"
os.makedirs(WORK, exist_ok=True)
CALL_SRC = ("import InteropProbe.Reader\n\n"
            "fun obtainTask(): OpaqueTask {\n"
            "    val task = Reader.ReadAsync()\n"
            "    return task\n"
            "}\n")
NOCALL_SRC = ("import InteropProbe.Reader\n\n"
              "fun obtainTask(): OpaqueTask {\n"
              "    return 0\n"
              "}\n")


def sens_variant(name, source_text, mode):
    work_kolt = WORK + "/task.kolt"
    with open(work_kolt, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(source_text)
    ok = build_task(work_kolt, WORK + "/task.ll", WORK + "/task.o",
                    WORK + "/libtask.so", f"sens-{name}")
    if not ok:
        failures.append(f"sens-build-{name}")
        return None
    rc, out, _ = run([HOST_EXE, mode, WORK + "/libtask.so"],
                     f"run-sens-{name}.log", timeout=60, env=ENV_DOTNET,
                     extra=f"sensitivity variant={name} same_paths_as_other_variant=True\n")
    expected = "RESULT=OK " if mode == "call" else "RESULT=OK_NO_CALL "
    if rc != 0 or expected not in (out + " "):
        failures.append(f"sens-run-{name}")
    dest = os.path.join(PRES, name)
    os.makedirs(dest, exist_ok=True)
    for fn in ("task.kolt", "task.ll", "task.o", "libtask.so"):
        shutil.copyfile(os.path.join(WORK, fn), os.path.join(dest, fn))
    return out


sens_call_out = sens_variant("call", CALL_SRC, "call")
sens_nocall_out = sens_variant("nocall", NOCALL_SRC, "nocall")

with open(os.path.join(LOGS, "sensitivity-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# same-path sensitivity summary recorded_utc={now()}\n")
    fh.write("same argv paths for both variants: compiler <work>/task.kolt <work>/task.ll "
             "--metadata <descriptor>; opt/llc <work>/task.ll -> <work>/task.o; "
             "gcc bridge.c <work>/task.o -> <work>/libtask.so; host <mode> <work>/libtask.so. "
             "Only the body lines of work/task.kolt differ (val+return task vs return 0); "
             "signature line, import, paths, bridge and host binary are identical.\n")

    def grab(text, key):
        # parse the RESULT= line only (early HOST_BEFORE lines also carry
        # invocations=0 and must not be matched)
        line = ""
        for ln in (text or "").splitlines():
            if ln.startswith("RESULT="):
                line = ln
        m = re.search(rf"\b{key}=([^\s]+)", line)
        return m.group(1) if m else "?"
    fh.write(f"call_variant invocations={grab(sens_call_out, 'invocations')} "
             f"bridgeCalls={grab(sens_call_out, 'bridgeCalls')} handle={grab(sens_call_out, 'handle')}\n")
    fh.write(f"nocall_variant invocations={grab(sens_nocall_out, 'invocations')} "
             f"bridgeCalls={grab(sens_nocall_out, 'bridgeCalls')} handle={grab(sens_nocall_out, 'handle')}\n")
    for name in ("call", "nocall"):
        for fn in ("task.kolt", "task.ll", "task.o", "libtask.so"):
            p = os.path.join(PRES, name, fn)
            if os.path.isfile(p):
                fh.write(f"preserved/{name}/{fn} sha256={sha(p)} size={os.path.getsize(p)}\n")
print("sensitivity-summary.log: written")

# --- preserved integer slice through the new compiler ------------------------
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
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj",
                    "-O0", ll, "-o", obj], f"llc-{variant}.log", env=ENV_LLVM)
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

# --- unsupported / binding failures ------------------------------------------
unsupported_summary = []
UNSUPPORTED = ["u-suspend", "u-await", "u-other-member", "u-task-as-int"]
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
    ("no-metadata", ["python3", COMPILER, SAMPLES + "/obtain-task.kolt",
                     BUILD + "/obtain-task-nometadata.ll"], "metadata descriptor"),
    ("tampered-metadata", ["python3", COMPILER, SAMPLES + "/obtain-task.kolt",
                           BUILD + "/obtain-task-tampered.ll",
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

# --- artifact manifest --------------------------------------------------------
man = os.path.join(LOGS, "artifact-manifest.log")
with open(man, "w", encoding="utf-8") as fh:
    fh.write(f"# artifact manifest recorded_utc={now()}\n")
    fh.write(f"fixture_dll sha256={sha(FIXTURE_DLL) if os.path.isfile(FIXTURE_DLL) else 'MISSING'} "
             f"size={os.path.getsize(FIXTURE_DLL) if os.path.isfile(FIXTURE_DLL) else 0}\n")
    fh.write(f"descriptor sha256={sha(DESCRIPTOR)} size={os.path.getsize(DESCRIPTOR)}\n")
    fh.write(open(DESCRIPTOR, encoding="utf-8").read())
    for root, _dirs, files in os.walk(BUILD):
        # skip dotnet build output trees; pinned separately by build logs
        rel_root = os.path.relpath(root, BUILD)
        if rel_root.split(os.sep)[0] in ("fixture-out", "host-out", "inspector-out"):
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
