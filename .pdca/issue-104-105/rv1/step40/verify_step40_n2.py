#!/usr/bin/env python3
"""Step 40 corrective (n=2) verifier: independent re-parse of runner
logs and candidate files (no re-execution). Writes
logs/verify-step40.log. Exit 0 iff every check passes."""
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
    "step40/check-report-step40-r1.md": "3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15",
    "step40/n1-snapshots/manifest.log": "020bc7f08726a1e5975bcb416a142a9b55205c901244c3ab6f669c05856dc385",
    "step40/n1-snapshots/compiler__kolt_mixed_native.py": "82f54207abb5e00f09806e9088c2eff1ddb13e709c72b613842a3f8c1aaa6868",
    "step40/n1-snapshots/host__Program.cs": "81d9571312cc01411d24a883324f29f58b960a072b94bd38e70ea794c1ab5996",
    "step40/n1-snapshots/samples__mixedsync.kolt": "2928a6c093a2c87a084d3fdfb816d169cdfedb5987326184bc267b1f195a6374",
}
for rel, want in PINS.items():
    p = os.path.join(RV1, rel)
    check(os.path.isfile(p) and sha(p) == want, f"pin {rel}")

for name, want in [
    ("env-opt-version.log", 0), ("env-llc-version.log", 0),
    ("env-dotnet-version.log", 0), ("env-gcc-version.log", 0),
    ("build-fixture.log", 0), ("build-inspector.log", 0),
    ("build-generated.log", 0), ("build-host.log", 0),
    ("compile-mixedsync-n2.log", 0), ("opt-verify-mixedsync.log", 0),
    ("llc-mixedsync.log", 0), ("gcc-link-mixedsync.log", 0),
    ("run-mixed-seed7.log", 0), ("run-mixed-seed1000.log", 0),
    ("run-usage-noargs.log", 2), ("run-usage-badseed.log", 2),
    ("compile-probe-u-unannotated.log", 1),
    ("compile-probe-u-managed-adjust.log", 1),
    ("compile-probe-u-managed-nontail.log", 1),
]:
    check(log_exit(name) == want, f"exit {name} == {want} (got {log_exit(name)})")
check("14.0.0" in read(LOGS + "/env-opt-version.log"), "pinned LLVM 14 opt version present")

desc = json.load(open(BUILD + "/metadata-descriptor.json", encoding="utf-8"))
check(desc.get("signatureBlobHex") == "00010808", "descriptor blob 00010808")
check(desc.get("parameterCount") == 1, "descriptor paramCount 1")
cap = json.load(open(BUILD + "/mixedsync-capability.json", encoding="utf-8"))
check(cap["kernel"]["adapterCalls"] == 1, "capability kernel adapterCalls=1")
check(cap["managedCaller"]["region"] == "managed-caller", "capability managedCaller region")
check(cap["managedCaller"]["callsNative"] == ["kernel"], "capability managedCaller callsNative kernel")
check(cap["managedCaller"]["generatedManaged"] == "MixedGenerated.ManagedCaller.managedCaller",
      "capability generatedManaged identity")

sample = read(SAMPLES + "/mixedsync.kolt") if (SAMPLES := STEP + "/samples") else ""
check("@managed" in sample and "fun managedCaller" in sample, "Kolt sample has @managed managedCaller")
check("@native" in sample and "fun kernel" in sample, "Kolt sample has @native kernel")

ir = read(BUILD + "/mixedsync.ll")
check('target triple = "x86_64-pc-linux-gnu"' in ir, "IR target triple")
check("define i32 @kernel(i32 %p0)" in ir, "IR defines kernel")
check("define i32 @caller" not in ir, "IR has no native @caller (managed caller is generated IL)")
check("define i32 @kolt_mixed_adjust_transition(i32 %arg)" in ir, "IR defines generated transition stub")
check("define void @kolt_mixed_set_adjust_callback(i32 (i32)* %cb)" in ir, "IR defines generated stub setter")
check("call i32 @kolt_mixed_adjust_transition(i32 %p0)" in ir, "kernel calls transition stub")
i_call = ir.index("call i32 @kolt_mixed_adjust_transition(i32 %p0)")
i_trace2 = ir.index("call void @kolt_mixed_trace(i32 2, i32 %v1)")
i_mul = ir.index("%v2 = mul i32 %v1, 2")
i_add = ir.index("%v3 = add i32 %v2, 5")
check(i_call < i_trace2 < i_mul < i_add, "IR order: transition return -> continuation trace -> mul -> add")
check("call i32 %cb(i32 %arg)" in ir, "stub calls registered callback pointer")
check("llvm.coro" not in ir, "IR has no coroutine intrinsics")
kt = ir[ir.index("define i32 @kernel"):]
check(kt.index("@kolt_mixed_adjust_transition") < kt.index("mul i32"), "kernel uses transition result before mul")

# Generated managed caller: source, metadata, IL (provenance from Kolt)
gen_cs = read(BUILD + "/generated/ManagedCaller.cs")
check(gen_cs.startswith("// Generated by isolated kolt_mixed_native2.py"), "generated C# header names Kolt compiler")
check('EntryPoint = "kernel"' in gen_cs, "generated C# P/Invoke EntryPoint=kernel")
check("CallingConvention = CallingConvention.Cdecl" in gen_cs, "generated C# P/Invoke Cdecl")
check("CallConvCdecl" in gen_cs, "generated C# applies CallConvCdecl")
check("CallConvSuppressGCTransition" not in gen_cs, "generated C# has no suppress callconv type")
check("SuppressGCTransition=false" not in gen_cs and "SuppressGCTransition = false" not in gen_cs,
      "generated C# claims no SuppressGCTransition DllImport argument")
check("LINK1_MANAGED_CALLER_ENTER" in gen_cs and "LINK5_MANAGED_CALLER_RETURN" in gen_cs,
      "generated caller traces LINK1/LINK5")
check("public static int managedCaller(int seed)" in gen_cs, "generated method maps Kolt managedCaller")
gen_meta = read(LOGS + "/metadata-inspector-generated.log")
check("Method=managedCaller" in gen_meta, "generated metadata has managedCaller")
check("Method=Native_kernel" in gen_meta and "PinvokeImpl" in gen_meta, "generated metadata Native_kernel PinvokeImpl")
gen_il = read(LOGS + "/il-inspector-generated.log")
check("EntryPoint=kernel;" in gen_il, "generated IL DllImport EntryPoint=kernel")
check("CallingConvention=2" in gen_il, "generated IL CallingConvention=2 (Cdecl)")
check("CallConvs=[System.Runtime.CompilerServices.CallConvCdecl]" in gen_il, "generated IL CallConvs=[CallConvCdecl]")
check("CallConvSuppressGCTransition" not in gen_il, "generated IL has no suppress callconv")
check("target=MixedGenerated.ManagedCaller.Native_kernel" in gen_il, "generated managedCaller IL calls Native_kernel P/Invoke")
gen_log = read(LOGS + "/generated-managed-source.log")
check("ManagedCaller.cs sha256=" in gen_log, "generated-source log binds generated file")

# Handwritten host: loader only, no kernel P/Invoke of its own
host_src = read(STEP + "/host/Program.cs")
check("MixedGenerated.ManagedCaller.managedCaller(seed)" in host_src, "host invokes generated managed entry")
check('EntryPoint = "kernel"' not in host_src, "host source has no kernel P/Invoke entry")
check("NativeCaller" not in host_src, "host source has no NativeCaller")
check("typeof(CallConvSuppressGCTransition)" not in host_src, "host never applies suppress callconv")
host_il = read(LOGS + "/il-inspector-host.log")
check("target=MixedGenerated.ManagedCaller.managedCaller" in host_il, "host Main IL calls generated managedCaller")
check("NativeCaller" not in host_il, "host IL has no NativeCaller")
check("EntryPoint=kernel;" not in host_il, "host IL has no kernel EntryPoint")
check("target=InteropProbe.SyncProbe.Adjust" in host_il, "host callback IL calls SyncProbe.Adjust")
check("Marshal.GetFunctionPointerForDelegate" in host_il, "host Main IL registers callback delegate")
meta_fix = read(LOGS + "/metadata-inspector-fixture.log")
check("Method=Adjust" in meta_fix and "SignatureBlobHex=00010808" in meta_fix, "fixture metadata Adjust blob")

fixture_src = read(STEP + "/fixture/SyncProbe.cs")
check("value * 3 + 1" in fixture_src, "fixture computes adapter result only")
check("* 2 + 5" not in fixture_src, "fixture does not compute kernel final")
bridge_src = read(STEP + "/bridge/bridge.c")
check("* 2 + 5" not in bridge_src
      and not re.search(r"(?m)^\s*(void|int|long)\s+kolt_mixed_adjust_transition\s*\(", bridge_src),
      "bridge has no kernel arithmetic and does not define the transition stub")
nm = read(LOGS + "/nm-lib-mixedsync.log")
for sym in ("T kernel", "T kolt_mixed_adjust_transition", "T kolt_mixed_set_adjust_callback"):
    check(sym in nm, f"lib exports {sym}")
check("T caller" not in nm, "lib has no native caller export (caller is managed IL)")


def check_run(logname, seed):
    out = read(LOGS + "/" + logname)
    lines = out.splitlines()
    mid = seed * 3 + 1
    final = mid * 2 + 5
    seq = [
        "LOADER_ENTER ", "LINK1_MANAGED_CALLER_ENTER ",
        "NATIVE_TRACE callId=1 stage=1 ", "NATIVE_TRACE callId=1 stage=10 ",
        "LINK3_MANAGED_CALLBACK_ENTER ", "FIXTURE_ADJUST_ENTER ",
        "FIXTURE_ADJUST_RETURN ", "LINK3_MANAGED_CALLBACK_RETURN ",
        "NATIVE_TRACE callId=1 stage=11 ", "NATIVE_TRACE callId=1 stage=2 ",
        "NATIVE_TRACE callId=1 stage=3 ", "LINK5_MANAGED_CALLER_RETURN ",
        "LOADER_RETURN ",
    ]
    idxs = []
    ok = True
    for prefix in seq:
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            ok = False
        idxs.append(hits[0] if hits else -1)
    check(ok and idxs == sorted(idxs), f"{logname} loader/generated-caller/native/callback/native/generated order, one event each")
    check(fld(lines[idxs[1]], "seed") == str(seed), f"{logname} LINK1 (generated caller) seed")
    check(fld(lines[idxs[2]], "value") == str(seed), f"{logname} kernel-enter value=seed")
    check(fld(lines[idxs[4]], "arg") == str(seed), f"{logname} callback arg=seed")
    check(fld(lines[idxs[7]], "result") == str(mid), f"{logname} callback result=mid")
    check(fld(lines[idxs[9]], "value") == str(mid), f"{logname} native continuation value=mid")
    check(fld(lines[idxs[10]], "value") == str(final), f"{logname} kernel result=final")
    check(fld(lines[idxs[11]], "result") == str(final), f"{logname} LINK5 (generated caller) result=final")
    check(fld(lines[idxs[12]], "result") == str(final), f"{logname} loader observes final")
    pids = {fld(lines[i], "pid") for i in idxs if fld(lines[i], "pid")}
    tids = {fld(lines[i], "osTid") for i in idxs if fld(lines[i], "osTid")}
    check(len(pids) == 1 and len(tids) == 1, f"{logname} single pid/osTid")
    check("CHECK_FAIL" not in out, f"{logname} no CHECK_FAIL")
    rl = next((ln for ln in lines if ln.startswith("RESULT=")), "")
    check(rl.startswith("RESULT=OK ") and fld(rl, "result") == str(final)
          and fld(rl, "callbackInvocations") == "1"
          and fld(rl, "fixtureInvocations") == "1"
          and fld(rl, "traceCalls") == "5", f"{logname} RESULT line traceCalls=5")


check_run("run-mixed-seed7.log", 7)
check_run("run-mixed-seed1000.log", 1000)

unsup = read(LOGS + "/unsupported-summary.log")
for tag in ("u-await", "u-unknown-managed", "u-no-import", "u-unannotated",
            "u-managed-adjust", "u-managed-nontail", "tampered-descriptor", "no-descriptor"):
    check(f"{tag} exit=1 ok=True output_exists_after=False managed_exists_after=False" in unsup,
          f"probe {tag} refused, no IR/managed output")
for d, fn in [("first-failed-n2", "build-generated.log"), ("first-failed-n2", "build-host.log"),
              ("first-failed", "build-host.log"), ("first-failed2", "compile-mixedsync.log")]:
    check(os.path.isfile(LOGS + f"/{d}/{fn}"), f"preserved {d}/{fn}")

boundary = read(STEP + "/native-region-boundary.md")
for phrase in [
    "only through an explicit adapter",
    "does not describe, and does not prove, a general automatic partitioner",
    "mid * 2 + 5",
    "EntryPoint = \"kernel\"",
    "has no `SuppressGCTransition` named argument",
    "CallConvCdecl",
    "generated managed caller",
    "SyncProbe.Adjust(expr)",
    "@managed",
]:
    check(phrase in boundary, f"boundary doc contains: {phrase[:48]}")
check("SuppressGCTransition=false" not in boundary and "SuppressGCTransition = false" not in boundary,
      "boundary claims no absent SuppressGCTransition=false DllImport argument")
for phrase in ["lend", "forced blocking GC", "eligibility", "ABA"]:
    check(phrase in boundary, f"boundary non-claim mentions: {phrase}")

summ = read(LOGS + "/mixed-summary.log")
for label, path in [
    ("libmixedsync_sha256", BUILD + "/libmixedsync.so"),
    ("bridge_sha256", STEP + "/bridge/bridge.c"),
    ("compiler_sha256", STEP + "/compiler/kolt_mixed_native2.py"),
    ("sample_sha256", STEP + "/samples/mixedsync.kolt"),
    ("host_sha256", STEP + "/host/Program.cs"),
    ("host_dll_sha256", BUILD + "/host-out/MixedHost.dll"),
    ("generated_cs_sha256", BUILD + "/generated/ManagedCaller.cs"),
    ("generated_csproj_sha256", BUILD + "/generated/MixedGenerated.csproj"),
    ("generated_dll_sha256", BUILD + "/generated-out/MixedGenerated.dll"),
    ("fixture_sha256", STEP + "/fixture/SyncProbe.cs"),
    ("mixedsync_ll_sha256", BUILD + "/mixedsync.ll"),
]:
    m = re.search(rf"{label}=([0-9a-f]{{64}})", summ)
    check(m is not None and m.group(1) == sha(path), f"summary {label} matches file")

diff = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=WT,
                      capture_output=True, text=True)
paths = [ln for ln in diff.stdout.splitlines() if ln.strip()]
check(diff.returncode == 0 and all(p.startswith(".pdca/") for p in paths),
      "tracked diff vs HEAD confined to .pdca/")
check(os.path.isfile(LOGS + "/task-start-compat-step40.log"), "task-start compat log present")

passed = sum(1 for c, _ in CHECKS if c)
with open(LOGS + "/verify-step40.log", "w", encoding="utf-8") as fh:
    fh.write("# step40 n=2 verify (independent re-parse, no re-execution)\n")
    for c, label in CHECKS:
        fh.write(f"{'PASS' if c else 'FAIL'} {label}\n")
    fh.write(f"RESULT {'PASS' if passed == len(CHECKS) else 'FAIL'} {passed}/{len(CHECKS)}\n")
print(f"RESULT {'PASS' if passed == len(CHECKS) else 'FAIL'} {passed}/{len(CHECKS)}")
sys.exit(0 if passed == len(CHECKS) else 1)
