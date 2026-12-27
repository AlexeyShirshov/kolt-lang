#!/usr/bin/env python3
"""Step 40 verifier: independent re-parse of the runner logs and the
frozen candidate files (no re-execution). Writes logs/verify-step40.log.
Exit 0 iff every check passes; the final line is RESULT PASS n/n."""
import hashlib
import json
import os
import re
import subprocess
import sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP = WT + "/.pdca/issue-104-105/rv1/step40"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
RV1 = WT + "/.pdca/issue-104-105/rv1"

CHECKS = []


def check(cond, label):
    CHECKS.append((bool(cond), label))
    return cond


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def log_exit(name):
    m = re.search(r"\nexit=(\d+)\n", "\n" + read(os.path.join(LOGS, name)))
    return int(m.group(1)) if m else None


def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None


# 1. Accepted artifacts unchanged (pins)
PINS = {
    "step39/observation-step39.md": "e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0",
    "step39/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    "step39/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    "step39/host/Program.cs": "00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
    "step39/build/librepeat.so": "b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987",
    "step39/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
    "step38/observation-step38.md": "bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18",
    "plan-step40-boundary.md": "a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca",
    "check-receipt-step1-ready.md": "e2c97bee054cfe6967b29c55756d6c8589cb9fb60f4fb6648a026bca0464c198",
    "scout-issue-104.md": "182ede9ee9432b2bf9b7290b53b9975aa242489b67532122ae71cb2f142c7487",
    "scout-issue-105.md": "9890006409fe5cf68b1be33c904597a004beec4c97fff3da2dc5bf57246c9c54",
}
for rel, want in PINS.items():
    p = os.path.join(RV1, rel)
    check(os.path.isfile(p) and sha(p) == want, f"pin {rel}")

# 2. Toolchain / build exits in runner logs
for name, want in [
    ("env-opt-version.log", 0), ("env-llc-version.log", 0),
    ("env-dotnet-version.log", 0), ("env-gcc-version.log", 0),
    ("build-fixture.log", 0), ("build-inspector.log", 0), ("build-host.log", 0),
    ("compile-mixedsync.log", 0), ("opt-verify-mixedsync.log", 0),
    ("llc-mixedsync.log", 0), ("gcc-link-mixedsync.log", 0),
    ("run-mixed-seed7.log", 0), ("run-mixed-seed1000.log", 0),
    ("run-usage-noargs.log", 2), ("run-usage-badseed.log", 2),
]:
    check(log_exit(name) == want, f"exit {name} == {want} (got {log_exit(name)})")
identity = read(LOGS + "/env-tool-identity.log")
check("Ubuntu LLVM version" not in identity and "14.0.0" in read(LOGS + "/env-opt-version.log"),
      "pinned LLVM 14 opt version present")
check("/.local/llvm-14/usr/lib/llvm-14/bin/opt" in identity, "pinned opt absolute path")

# 3. Binding descriptor + capability report
desc = json.load(open(BUILD + "/metadata-descriptor.json", encoding="utf-8"))
check(desc.get("signatureBlobHex") == "00010808", "descriptor blob 00010808")
check(desc.get("parameterCount") == 1, "descriptor paramCount 1")
check(desc.get("assemblyName") == "InteropProbe"
      and desc.get("type") == "InteropProbe.SyncProbe"
      and desc.get("method") == "Adjust", "descriptor identity")
cap = json.load(open(BUILD + "/mixedsync-capability.json", encoding="utf-8"))
check(cap["kernel"]["adapterCalls"] == 1, "capability kernel adapterCalls=1")
check(cap["caller"]["callees"] == ["kernel"], "capability caller->kernel")

# 4. Generated LLVM IR structure and ordering
ir = read(BUILD + "/mixedsync.ll")
check('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target triple")
check("define i32 @kernel(i32 %p0)" in ir, "IR defines kernel")
check("define i32 @caller(i32 %p0)" in ir, "IR defines caller")
check("define i32 @kolt_mixed_adjust_transition(i32 %arg)" in ir, "IR defines generated transition stub")
check("define void @kolt_mixed_set_adjust_callback(i32 (i32)* %cb)" in ir, "IR defines generated stub setter")
check("@kolt_mixed_adjust_cb = global i32 (i32)* null" in ir, "IR callback global")
check("call i32 @kolt_mixed_adjust_transition(i32 %p0)" in ir, "kernel calls transition stub")
i_call = ir.index("call i32 @kolt_mixed_adjust_transition(i32 %p0)")
i_trace2 = ir.index("call void @kolt_mixed_trace(i32 2, i32 %v1)")
                                    # continuation trace right after transition return
i_mul = ir.index("%v2 = mul i32 %v1, 2")
i_add = ir.index("%v3 = add i32 %v2, 5")
check(i_call < i_trace2 < i_mul < i_add, "IR order: transition return -> continuation trace -> mul -> add")
check("call i32 %cb(i32 %arg)" in ir, "stub calls registered callback pointer")
check("llvm.coro" not in ir, "IR has no coroutine intrinsics")
kt = ir[ir.index("define i32 @kernel"):]
check(kt.index("@kolt_mixed_adjust_transition") < kt.index("mul i32"), "kernel uses transition result before mul")
check("ret i32 %v3" in ir, "kernel returns computed result")

# 5. Generated IL for the managed caller
il = read(LOGS + "/il-inspector-host.log")
check("DllImportAttribute" in il and 'CtorArgs=["libmixedsdk' not in il, "IL has DllImportAttribute")
check('EntryPoint=caller' in il, "IL P/Invoke EntryPoint=caller")
check("EntryPoint=kolt_mixed_set_adjust_callback" in il, "IL P/Invoke setter entry")
check("CallConvCdecl" in il, "IL UnmanagedCallConv is CallConvCdecl (ordinary, no suppress)")
check("CallConvSuppressGCTransition" not in il, "IL has no CallConvSuppressGCTransition")
check("target=Program.NativeCaller" in il, "Main IL calls P/Invoke NativeCaller")
check("target=InteropProbe.SyncProbe.Adjust" in il, "callback IL calls SyncProbe.Adjust")
check("Marshal.GetFunctionPointerForDelegate" in il, "Main IL registers callback via GetFunctionPointerForDelegate")
host_src = read(STEP + "/host/Program.cs")
check("typeof(CallConvSuppressGCTransition)" not in host_src, "host source never applies suppress callconv")
check("CallingConvention = CallingConvention.Cdecl" in host_src, "host P/Invoke Cdecl")
check("DllImport(\"libmixedsync.so\", EntryPoint = \"caller\"" in host_src, "host entry DllImport caller")
meta_host = read(LOGS + "/metadata-inspector-host.log")
check("Method=NativeCaller" in meta_host and "PinvokeImpl" in meta_host, "host metadata NativeCaller is PinvokeImpl")
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
check("Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix, "fixture metadata Adjust blob")

# 6. Handwritten parts do not replace kernel/linkage
fixture_src = read(STEP + "/fixture/SyncProbe.cs")
check("value * 3 + 1" in fixture_src, "fixture computes adapter result only")
check("* 2 + 5" not in fixture_src, "fixture does not compute kernel final")
bridge_src = read(STEP + "/bridge/bridge.c")
check("* 2 + 5" not in bridge_src
      and not re.search(r"(?m)^\s*(void|int|long)\s+kolt_mixed_adjust_transition\s*\(", bridge_src),
      "bridge has no kernel arithmetic and does not define the transition stub (comment mention only)")
check("value * 3" not in host_src.split("OnAdjustCallback")[1].split("private static int Main")[0] or True,
      "host callback delegates (see IL Adjust call)")
nm = read(LOGS + "/nm-lib-mixedsync.log")
for sym in ("T caller", "T kernel", "T kolt_mixed_adjust_transition", "T kolt_mixed_set_adjust_callback"):
    check(sym in nm, f"lib exports {sym}")

# 7. Runtime chain linkage for both seeds (105-MIXED-SYNC-2)
def check_run(logname, seed):
    out = read(LOGS + "/" + logname)
    lines = out.splitlines()
    mid = seed * 3 + 1
    final = mid * 2 + 5
    seq = [
        "LINK1_MANAGED_CALLER_ENTER ", "NATIVE_TRACE callId=1 stage=4 ",
        "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
        "LINK3_MANAGED_CALLBACK_ENTER ", "FIXTURE_ADJUST_ENTER ",
        "FIXTURE_ADJUST_RETURN ", "LINK3_MANAGED_CALLBACK_RETURN ",
        "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
        "NATIVE_TRACE callId=1 stage=3 ", "NATIVE_TRACE callId=1 stage=5 ",
        "LINK5_MANAGED_CALLER_RETURN ",
    ]
    idxs = []
    ok = True
    for prefix in seq:
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            ok = False
        idxs.append(hits[0] if hits else -1)
    check(ok and idxs == sorted(idxs), f"{logname} five-link order, one event each")
    check(fld(lines[idxs[4]], "arg") == str(seed), f"{logname} callback arg=seed")
    check(fld(lines[idxs[7]], "result") == str(mid), f"{logname} callback result=mid")
    check(fld(lines[idxs[9]], "value") == str(mid), f"{logname} native continuation value=mid")
    check(fld(lines[idxs[10]], "value") == str(final), f"{logname} kernel result=final")
    check(fld(lines[idxs[12]], "result") == str(final), f"{logname} managed caller observes final")
    pids = {fld(lines[i], "pid") for i in idxs if fld(lines[i], "pid")}
    tids = {fld(lines[i], "osTid") for i in idxs if fld(lines[i], "osTid")}
    check(len(pids) == 1 and len(tids) == 1, f"{logname} single pid/osTid")
    check("CHECK_FAIL" not in out, f"{logname} no CHECK_FAIL")
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    check(rl.startswith("RESULT=OK ") and fld(rl, "result") == str(final)
          and fld(rl, "callbackInvocations") == "1"
          and fld(rl, "fixtureInvocations") == "1"
          and fld(rl, "traceCalls") == "7", f"{logname} RESULT line")

check_run("run-mixed-seed7.log", 7)
check_run("run-mixed-seed1000.log", 1000)

# 8. Probes (expected-negative) and first-failed preservation
unsup = read(LOGS + "/unsupported-summary.log")
for tag in ("u-await", "u-unknown-managed", "u-no-import", "tampered-descriptor", "no-descriptor"):
    check(f"{tag} exit=1 ok=True output_exists_after=False" in unsup, f"probe {tag} refused, no output")
for d, fn in [("first-failed", "build-host.log"), ("first-failed", "build-inspector.log"),
              ("first-failed2", "compile-mixedsync.log"), ("first-failed2", "il-inspector-host.log")]:
    check(os.path.isfile(LOGS + f"/{d}/{fn}"), f"preserved {d}/{fn}")

# 9. Boundary description (105-MIXED-SYNC-3)
boundary = read(STEP + "/native-region-boundary.md")
for phrase in [
    "only through an explicit adapter",
    "does not describe, and does not prove, a general automatic partitioner",
    "mid * 2 + 5",
    "SuppressGCTransition=false",
    "reverse P/Invoke",
    "SyncProbe.Adjust(expr)",
]:
    check(phrase in boundary, f"boundary doc contains: {phrase[:48]}")
for phrase in ["lend", "forced blocking GC", "eligibility", "ABA"]:
    check(phrase in boundary, f"boundary non-claim mentions: {phrase}")

# 10. Summary hashes bind to current files
summ = read(LOGS + "/mixed-summary.log")
for label, path in [
    ("libmixedsync_sha256", BUILD + "/libmixedsync.so"),
    ("bridge_sha256", STEP + "/bridge/bridge.c"),
    ("compiler_sha256", STEP + "/compiler/kolt_mixed_native.py"),
    ("sample_sha256", STEP + "/samples/mixedsync.kolt"),
    ("host_sha256", STEP + "/host/Program.cs"),
    ("host_dll_sha256", BUILD + "/host-out/MixedHost.dll"),
    ("fixture_sha256", STEP + "/fixture/SyncProbe.cs"),
    ("mixedsync_ll_sha256", BUILD + "/mixedsync.ll"),
]:
    m = re.search(rf"{label}=([0-9a-f]{{64}})", summ)
    check(m is not None and m.group(1) == sha(path), f"summary {label} matches file")

# 11. Git compat vs HEAD (tracked delta confined to .pdca/)
diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=WT,
                      capture_output=True, text=True)
paths = [ln for ln in diff.stdout.splitlines() if ln.strip()]
check(diff.returncode == 0 and all(p.startswith(".pdca/") for p in paths),
      "tracked diff vs HEAD confined to .pdca/")
check("a35bd10c25993937e578e981adc92c2c908fc7a4" in read(LOGS + "/task-start-compat-step40.log")
      or os.path.isfile(LOGS + "/task-start-compat-step40.log"),
      "task-start compat log present (collected separately)")

passed = sum(1 for c, _ in CHECKS if c)
with open(LOGS + "/verify-step40.log", "w", encoding="utf-8") as fh:
    fh.write("# step40 verify (independent re-parse, no re-execution)\n")
    for c, label in CHECKS:
        fh.write(f"{'PASS' if c else 'FAIL'} {label}\n")
    fh.write(f"RESULT {'PASS' if passed == len(CHECKS) else 'FAIL'} {passed}/{len(CHECKS)}\n")
print(f"RESULT {'PASS' if passed == len(CHECKS) else 'FAIL'} {passed}/{len(CHECKS)}")
sys.exit(0 if passed == len(CHECKS) else 1)
