#!/usr/bin/env python3
"""Step 69 runner: protective G1 evidence on the accepted step-39
fix-2 generation-aware prototype line (compiler/bridge/fixtures copied
byte-identical into proto/; only the copied host gains mode g1reuse).
Builds librepeat69.so via the pinned user-local LLVM 14 absolute paths
(compiled sample -> opt verify -> coroutine lowering -> llc x86_64 ->
gcc link with the copied bridge), then runs:
  - g1reuse seed 7 and seed 1000 (9 pending cycles each in one process;
    at live cycle 9 = generation 9 on slot 0, the closed cycle-1
    identity generation 1 / slot 0 is presented to every protected
    entry: admission of the current identity is distinguished from
    refusal of the old before any Task/frame/outcome access right, a
    second thread hammers the stale identity while cycle 9 is pending,
    and a post-completion station refuses stale again before cleanup;
    cycle 9 then completes through the actual generated path with
    exactly one outcome and one cleanup),
  - canonical after + obtain controls on the same library.
Every run gets its own log under logs/ with argv/cwd/exit/stdout/
stderr and UTC start/end. Exit 0 iff all required behavior holds."""
import datetime, hashlib, json, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S39 = WT + "/.pdca/issue-104-105/rv1/step39"
STEP = WT + "/.pdca/issue-104-105/rv1/step69"
PROTO = STEP + "/proto"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"
HOME = os.path.expanduser("~")
LLVM14 = HOME + "/.local/llvm-14"
LLVM_BIN = LLVM14 + "/usr/lib/llvm-14/bin"
OPT = LLVM_BIN + "/opt"
LLC = LLVM_BIN + "/llc"
LLVM_NM = LLVM_BIN + "/llvm-nm"
LLVM_OBJDUMP = LLVM_BIN + "/llvm-objdump"
GCC = "/usr/bin/gcc"
DOTNET = HOME + "/.dotnet/dotnet"
LD_PATH = LLVM14 + "/usr/lib/llvm-14/lib:" + LLVM14 + "/usr/lib/x86_64-linux-gnu"
COMPILER = PROTO + "/compiler/kolt_repeat_native.py"
BRIDGE = PROTO + "/bridge/bridge.c"
SAMPLE = PROTO + "/samples/migrationawait.kolt"
DESCRIPTOR = BUILD + "/metadata-descriptor.json"
LIB = BUILD + "/librepeat69.so"
HOST_EXE = BUILD + "/host69-out/ProbeHost"
INSPECTOR_EXE = BUILD + "/inspector-out/Step39Inspector"

os.makedirs(LOGS, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)

ENV_LLVM = dict(os.environ); ENV_LLVM["LD_LIBRARY_PATH"] = LD_PATH
ENV_DOTNET = dict(os.environ)
ENV_DOTNET["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
ENV_DOTNET["DOTNET_NOLOGO"] = "1"
ENV_DOTNET["LD_LIBRARY_PATH"] = LD_PATH

def sha(p):
    if not os.path.isfile(p):
        return "MISSING"
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def run(argv, logname, cwd=WT, timeout=180, env=None, extra=""):
    log = os.path.join(LOGS, logname)
    start = now()
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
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

def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None

def find_line(out, prefix, key=None, val=None):
    for ln in (out or "").splitlines():
        if ln.startswith(prefix) and (key is None or fld(ln, key) == val):
            return ln
    return ""

failures = []
summary = []

# --- environment inventory ---
for name, argv, env in [
    ("env-git-toplevel.log", ["git", "rev-parse", "--show-toplevel"], None),
    ("env-git-branch.log", ["git", "branch", "--show-current"], None),
    ("env-git-head.log", ["git", "rev-parse", "HEAD"], None),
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

# --- tool identity (pinned user-local LLVM 14) ---
with open(os.path.join(LOGS, "env-tool-identity.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# tool identity recorded_utc={now()}\n")
    for label, p in [("opt", OPT), ("llc", LLC), ("llvm-config", LLVM_BIN + "/llvm-config"),
                     ("llvm-nm", LLVM_NM), ("llvm-objdump", LLVM_OBJDUMP),
                     ("gcc", GCC), ("dotnet", DOTNET)]:
        fh.write(f"{label}={p} exists={os.path.isfile(p)} sha256={sha(p) if os.path.isfile(p) else 'MISSING'}\n")
    fh.write(f"LD_LIBRARY_PATH={LD_PATH}\n")
    fh.write("note: pinned user-local LLVM 14; extracted tools need LD_LIBRARY_PATH above; own binaries carry rpath where applicable\n")

# --- identity pins: accepted step-39 originals unchanged; proto copies identical except host69 ---
PINS = {
    S39 + "/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    S39 + "/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    S39 + "/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
    S39 + "/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
    S39 + "/round1-probehost/Program.cs": "f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea",
    PROTO + "/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    PROTO + "/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    PROTO + "/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
    PROTO + "/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
}
with open(os.path.join(LOGS, "identity-pins.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# identity pins recorded_utc={now()}\n")
    for p, want in PINS.items():
        got = sha(p)
        ok = got == want
        fh.write(f"{os.path.relpath(p, WT)} sha256={got} expected={want} match={ok}\n")
        if not ok:
            failures.append(f"pin-{os.path.relpath(p, WT)}")
    fh.write(f"proto/host69/Program.cs sha256={sha(PROTO + '/host69/Program.cs')} (patched copy; original step39 probehost pinned above unchanged)\n")
    fh.write(f"step39 descriptor source sha256={sha(S39 + '/build/metadata-descriptor.json')}\n")

def dotnet_build(proj, outdir, logname):
    rc, _, _ = run([DOTNET, "build", proj, "-c", "Release", "-o", outdir, "--nologo", "-v", "q"],
                   logname, timeout=300, env=ENV_DOTNET)
    return rc

if dotnet_build(PROTO + "/fixture-cancel/InteropProbe.csproj", BUILD + "/fixture-cancel-out",
                "build-fixture-cancel.log") != 0:
    failures.append("build-fixture-cancel")
FIXTURE_DLL = BUILD + "/fixture-cancel-out/InteropProbe.dll"
if not os.path.isfile(FIXTURE_DLL):
    failures.append("fixture-cancel-dll-missing")

if dotnet_build(PROTO + "/inspector/Step39Inspector.csproj", BUILD + "/inspector-out",
                "build-inspector.log") != 0:
    failures.append("build-inspector")

# descriptor: byte-identical copy of the accepted step-39 descriptor
import shutil
shutil.copyfile(S39 + "/build/metadata-descriptor.json", DESCRIPTOR)
descriptor = json.load(open(DESCRIPTOR, encoding="utf-8"))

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

identity_ok = False
if os.path.isfile(INSPECTOR_EXE) and os.path.isfile(FIXTURE_DLL):
    rc, out, _ = run([INSPECTOR_EXE, FIXTURE_DLL], "metadata-inspector-cancel.log", timeout=120, env=ENV_DOTNET)
    r = resolve_blob(out)
    with open(os.path.join(LOGS, "metadata-blob-compare.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# metadata blob compare recorded_utc={now()}\n")
        fh.write(f"fixture_cancel_resolved={r}\n")
        fh.write(f"descriptor_blob={descriptor.get('signatureBlobHex')} name={descriptor.get('returnTypeRefName')} ns={descriptor.get('returnTypeRefNamespace')} kind={descriptor.get('returnCodedKind')} arg={descriptor.get('returnGenericArgElementType')}\n")
        # Resolved TypeRef identity (kind/name/namespace/generic-arg) must match
        # the descriptor; the raw coded-index blob byte is assembly-local
        # (completed fixture row 14 -> 0x39, cancel fixture row 16 -> 0x41),
        # exactly as recorded by the accepted step-39 compare.
        identity_ok = bool(r) \
            and r[3] == descriptor.get("returnTypeRefName") \
            and r[4] == descriptor.get("returnTypeRefNamespace") \
            and r[1] == descriptor.get("returnCodedKind") \
            and r[5] == descriptor.get("returnGenericArgElementType")
        fh.write(f"fixture_cancel_matches_descriptor_resolved_identity={identity_ok}\n")
        fh.write(f"raw_blob_equal={r[0] == descriptor.get('signatureBlobHex') if r else False} (assembly-local coded byte; not part of identity)\n")
        fh.write(f"descriptor_copy_sha256={sha(DESCRIPTOR)} step39_source_sha256={sha(S39 + '/build/metadata-descriptor.json')}\n")
    if rc != 0 or not identity_ok:
        failures.append("metadata-identity")
else:
    failures.append("inspector-inputs-missing")

if dotnet_build(PROTO + "/host69/ProbeHost.csproj", BUILD + "/host69-out", "build-host69.log") != 0 \
        or not os.path.isfile(HOST_EXE):
    failures.append("build-host69")

def build_lib():
    ll = BUILD + "/migrationawait.ll"
    lowered = BUILD + "/migrationawait-lowered.ll"
    obj = BUILD + "/migrationawait.o"
    capreport = BUILD + "/capability.json"
    rc, _, _ = run(["python3", COMPILER, SAMPLE, ll, "--metadata", DESCRIPTOR,
                    "--capability-report", capreport], "compile-migrationawait.log", timeout=120)
    if rc != 0 or not os.path.isfile(ll):
        failures.append("compile")
        return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", ll], "opt-verify-pre.log", env=ENV_LLVM, timeout=120)
    if rc != 0:
        failures.append("opt-verify-pre"); return False
    rc, _, _ = run([OPT, "--enable-new-pm=0", "-coro-early", "-coro-split", "-coro-elide",
                    "-coro-cleanup", ll, "-S", "-o", lowered], "opt-lower.log", env=ENV_LLVM, timeout=120)
    if rc != 0 or not os.path.isfile(lowered):
        failures.append("opt-lower"); return False
    rc, _, _ = run([OPT, "-disable-output", "-passes=verify", lowered], "opt-verify-lowered.log", env=ENV_LLVM, timeout=120)
    if rc != 0:
        failures.append("opt-verify-lowered"); return False
    rc, _, _ = run([LLC, "-mtriple=x86_64-pc-linux-gnu", "-filetype=obj", "-O0", lowered, "-o", obj],
                   "llc.log", env=ENV_LLVM, timeout=120)
    if rc != 0 or not os.path.isfile(obj):
        failures.append("llc"); return False
    rc, _, _ = run([LLVM_NM, obj], "nm-obj.log", env=ENV_LLVM, timeout=120)
    if rc != 0:
        failures.append("nm-obj")
    rc, _, _ = run([GCC, "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                    BRIDGE, obj, "-o", LIB], "link-lib.log", timeout=120)
    if rc != 0 or not os.path.isfile(LIB):
        failures.append("link"); return False
    rc, _, _ = run([LLVM_NM, "-D", LIB], "nm-lib.log", env=ENV_LLVM, timeout=120)
    if rc != 0:
        failures.append("nm-lib")
    return True

def g1_check(out, seed_base):
    problems = []
    lines = (out or "").splitlines()
    cyc_ok = [ln for ln in lines if ln.startswith("SEQ_CYCLE_OK ")]
    if len(cyc_ok) != 9:
        problems.append(f"SEQ_CYCLE_OK={len(cyc_ok)} expected=9")
    cyc9 = next((ln for ln in cyc_ok if fld(ln, "cycle") == "9"), "")
    exp9 = str(seed_base + 8 + 35)
    if fld(cyc9, "result") != exp9:
        problems.append(f"cycle9 result={fld(cyc9,'result')} expected={exp9}")
    if fld(cyc9, "claim") != "1" or fld(cyc9, "resume_count") != "1" or fld(cyc9, "origin") != "1" \
            or fld(cyc9, "generation") != "9" or fld(cyc9, "token") != "0x48" \
            or fld(cyc9, "liveAfter") != "0" or fld(cyc9, "ownershipActiveAfter") != "0":
        problems.append(f"cycle9 binding: {cyc9[:220]}")
    # same physical pool slot: TOKEN_CREATE gen1 and gen9 share token ptr, slot 0
    tc = [ln for ln in lines if ln.startswith("TOKEN_CREATE ")]
    tc1 = next((ln for ln in tc if fld(ln, "generation") == "1"), "")
    tc9 = next((ln for ln in tc if fld(ln, "generation") == "9"), "")
    if not tc1 or not tc9 or fld(tc1, "token") != fld(tc9, "token"):
        problems.append(f"TOKEN_CREATE gen1/gen9 token ptr mismatch: {tc1[:120]} | {tc9[:120]}")
    if fld(tc1, "slot") != "0" or fld(tc9, "slot") != "0" or fld(tc1, "handle") != "0x8" or fld(tc9, "handle") != "0x48":
        problems.append("TOKEN_CREATE slot/handle mismatch gen1/gen9")
    admit1 = find_line(out, "G1_CURRENT_ADMIT_1 ")
    refuse1 = find_line(out, "G1_STALE_REFUSE_1 ")
    admit2 = find_line(out, "G1_CURRENT_ADMIT_2 ")
    hammer = find_line(out, "G1_HAMMER ")
    postc = find_line(out, "G1_STALE_POSTCOMPLETE ")
    resumed9 = find_line(out, "SEQ_RESUMED ", "cycle", "9")
    cleanup9 = find_line(out, "SEQ_CLEANUP ", "cycle", "9")
    expect = [
        (admit1, {"resolvedNonNull": "True", "genQuery": "9", "ownershipState": "0", "isRetired": "0",
                  "childMatchesYield": "True", "curClaim": "0", "curOutcome": "0", "curAcked": "0",
                  "curTaskStatus": "WaitingForActivation", "liveTokens": "1", "ownershipActive": "1"}, "ADMIT_1"),
        (refuse1, {"staleGeneration": "1", "curGeneration": "9", "genQuery": "-1", "isRetired": "-1",
                   "retiredClaim": "-1", "ownershipState": "-1", "resolved": "0x0", "tryResume": "-1",
                   "closeForTeardown": "-1", "releaseResume": "0", "waitResumeDone": "-1",
                   "tokenRelease": "0", "resume": "-2147483648", "ack": "-2147483648",
                   "afterClaim": "0", "afterOutcome": "0", "afterAcked": "0", "afterDone": "0",
                   "afterResumeCount": "0", "afterTaskStatus": "WaitingForActivation",
                   "liveTokensAfter": "1", "ownershipActiveAfter": "1", "parentDone": "0",
                   "childDone": "0", "curGenQueryAfter": "9"}, "STALE_REFUSE_1"),
        (admit2, {"sameResolvedAsAdmit1": "True", "genQuery": "9", "ownershipState": "0",
                  "curClaim": "0", "curOutcome": "0", "curAcked": "0", "liveTokens": "1",
                  "ownershipActive": "1"}, "ADMIT_2"),
        (hammer, {"iterations": "300", "joined": "True", "resumeRefused": "300", "ackRefused": "300",
                  "tryRefused": "300", "closeRefused": "300", "releaseResumeRefused": "300",
                  "waitRefused": "300", "tokenRelease0": "300", "genMinus1": "300",
                  "ownStateMinus1": "300", "isRetiredMinus1": "300", "retiredClaimMinus1": "300",
                  "resolveNull": "300", "afterClaim": "0", "afterOutcome": "0", "afterAcked": "0",
                  "afterResumeCount": "0", "afterTaskStatus": "WaitingForActivation",
                  "liveTokensAfter": "1", "ownershipActiveAfter": "1", "curGenQueryAfter": "9"}, "HAMMER"),
        (postc, {"resume": "-2147483648", "ack": "-2147483648", "tokenRelease": "0",
                 "closeForTeardown": "-1", "tryResume": "-1", "genQuery": "-1",
                 "ownershipState": "-1", "isRetired": "-1", "curResult": exp9, "curClaim": "1",
                 "curResumeCount": "1", "curDone": "1", "liveTokens": "1", "ownershipActive": "0",
                 "curGenQueryAfter": "9"}, "POSTCOMPLETE"),
        (resumed9, {"tokenResult": exp9, "claim": "1", "resume_count": "1", "origin": "1",
                    "done": "1", "generation": "9"}, "SEQ_RESUMED9"),
        (cleanup9, {"destroys": "2", "tokenRelease": "1/0", "retiredClaim": "1",
                    "liveTokensAfter": "0", "ownershipActiveAfter": "0", "generation": "9"}, "CLEANUP9"),
    ]
    for ln, fields, label in expect:
        if not ln:
            problems.append(f"missing {label}")
            continue
        for k, v in fields.items():
            if fld(ln, k) != v:
                problems.append(f"{label} field {k}={fld(ln,k)} expected={v}")
    if hammer and fld(hammer, "hammerOsTid") == fld(hammer, "loopOsTid"):
        problems.append("hammer tid == loop tid (no second thread)")
    # ordering: ADMIT_1 < first stage13 after it < REFUSE_1 < ADMIT_2 < HAMMER < RESUMED9 < POSTCOMPLETE < CLEANUP9
    def idx_of(prefix, key=None, val=None):
        for i, ln in enumerate(lines):
            if ln.startswith(prefix) and (key is None or fld(ln, key) == val):
                return i
        return -1
    i_admit1 = idx_of("G1_CURRENT_ADMIT_1 ")
    i_refuse1 = idx_of("G1_STALE_REFUSE_1 ")
    i_admit2 = idx_of("G1_CURRENT_ADMIT_2 ")
    i_hammer = idx_of("G1_HAMMER ")
    i_resumed = idx_of("SEQ_RESUMED ", "cycle", "9")
    i_postc = idx_of("G1_STALE_POSTCOMPLETE ")
    i_cleanup = idx_of("SEQ_CLEANUP ", "cycle", "9")
    i_stage13 = next((i for i, ln in enumerate(lines) if i > i_admit1 and "RESUME_TRACE stage=13" in ln), -1)
    if not (0 <= i_admit1 < i_stage13 < i_refuse1 < i_admit2 < i_hammer < i_resumed < i_postc < i_cleanup):
        problems.append(f"ordering admit1={i_admit1} stage13={i_stage13} refuse1={i_refuse1} admit2={i_admit2} hammer={i_hammer} resumed={i_resumed} postc={i_postc} cleanup={i_cleanup}")
    n13 = sum(1 for ln in lines if "RESUME_TRACE stage=13" in ln)
    if n13 < 606:
        problems.append(f"stage13 trace count={n13} expected>=606 (station1 2 + hammer 600 + postcomplete 2 + cleanup retired 2)")
    for pat, want in [("OWNERSHIP_RESUME_STALE_REFUSED", 301), ("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED", 301),
                      ("OWNERSHIP_RESUME_RELEASE_STALE_REFUSED", 300), ("OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED", 300)]:
        cnt = sum(1 for ln in lines if pat in ln)
        if cnt < want:
            problems.append(f"{pat} count={cnt} expected>={want}")
    result = find_line(out, "RESULT=")
    if not (result.startswith("RESULT=OK ") and fld(result, "mode") == "g1reuse" and fld(result, "cycles") == "9"
            and fld(result, "generations") == "9" and fld(result, "bridgeTokenCreate") == "9"
            and fld(result, "bridgeTokenRelease") == "9" and fld(result, "liveTokens") == "0"):
        problems.append(f"RESULT line: {result[:220]}")
    if (out or "").count("HOST_LIB_LOADED") != 1:
        problems.append("HOST_LIB_LOADED count != 1")
    return problems

if build_lib() and not failures:
    for seed_base in (7, 1000):
        logname = f"run-g1reuse-seed{seed_base}.log"
        rc, out, err = run([HOST_EXE, "g1reuse", LIB, str(seed_base), "9"], logname, timeout=180,
                           env=ENV_DOTNET,
                           extra=f"step69 G1 process: cycles 1..9 pending await on actual generated path (seedBase={seed_base}); at live cycle 9 (gen9 slot0) closed gen1/slot0 identity presented at current/stale/concurrent/postcomplete stations; cycle9 expected result={seed_base + 8 + 35}")
        problems = g1_check(out, seed_base)
        ok = (rc == 0 and err == "" and "CHECK_FAIL" not in out and "Unhandled exception" not in out and not problems)
        summary.append((f"g1reuse-seed{seed_base}", rc, f"problems={problems[:4]}", ok))
        if not ok:
            failures.append(f"g1reuse-seed{seed_base}")
            for p in problems[:6]:
                print(f"  g1 problem seed={seed_base}: {p}")

    rc, out, err = run([HOST_EXE, "after", LIB, "7"], "run-after-seed7.log", timeout=120, env=ENV_DOTNET,
                       extra="canonical pending direct-resume control on step69 library: genuine suspension, gate completion, direct CLR continuation resume exactly once, result 42 claim=1")
    rl = find_line(out, "RESULT=")
    ok = (rc == 0 and err == "" and "CHECK_FAIL" not in out and rl.startswith("RESULT=OK ")
          and fld(rl, "mode") == "after" and "claim=1" in rl
          and "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in out)
    summary.append(("after-seed7", rc, rl, ok))
    if not ok:
        failures.append("run-after-seed7")

    rc, out, err = run([HOST_EXE, "obtain", LIB], "run-obtain.log", timeout=120, env=ENV_DOTNET,
                       extra="canonical Task-only obtain control on step69 library: read_async only")
    rl = find_line(out, "RESULT=")
    ok = (rc == 0 and err == "" and rl.startswith("RESULT=OK") and fld(rl, "mode") == "obtain")
    summary.append(("obtain", rc, rl, ok))
    if not ok:
        failures.append("run-obtain")

    # tampered / missing descriptor rejections (semantic probes, as step 39)
    tampered = dict(descriptor)
    blob = descriptor.get("signatureBlobHex", "")
    if blob and len(blob) > 14:
        tampered["signatureBlobHex"] = blob[:12] + "09" + blob[14:]
    tampered["returnGenericArgElementType"] = "09"
    with open(BUILD + "/metadata-descriptor-TAMPERED.json", "w", encoding="utf-8") as fh:
        json.dump(tampered, fh, indent=2, sort_keys=True); fh.write("\n")
    probes = []
    for pth in (BUILD + "/migrationawait-tampered.ll", BUILD + "/migrationawait-nometadata.ll"):
        if os.path.isfile(pth):
            os.remove(pth)
    rc, out, err = run(["python3", COMPILER, SAMPLE, BUILD + "/migrationawait-tampered.ll",
                        "--metadata", BUILD + "/metadata-descriptor-TAMPERED.json"],
                       "compile-tampered-metadata.log", timeout=60)
    probes.append(("tampered-descriptor", rc, "unsupported" in err or "mismatch" in err,
                   os.path.exists(BUILD + "/migrationawait-tampered.ll")))
    rc, out, err = run(["python3", COMPILER, SAMPLE, BUILD + "/migrationawait-nometadata.ll"],
                       "compile-no-metadata.log", timeout=60)
    probes.append(("no-descriptor", rc, "unsupported" in err or "metadata" in err,
                   os.path.exists(BUILD + "/migrationawait-nometadata.ll")))
    with open(os.path.join(LOGS, "unsupported-summary.log"), "w", encoding="utf-8") as fh:
        fh.write(f"# step69 binding probes recorded_utc={now()}\n")
        for name, rc, has_diag, exists_after in probes:
            fh.write(f"{name} exit={rc} diag={has_diag} output_exists_after={exists_after}\n")
            if rc == 0 or not has_diag or exists_after:
                failures.append(f"probe-{name}")
else:
    summary.append(("build", 1, "build_lib failed or earlier failures", False))

with open(os.path.join(LOGS, "run-summary.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# step69 run summary recorded_utc={now()}\n")
    for name, rc, rl, ok in summary:
        fh.write(f"{name} exit={rc} ok={ok} detail={rl}\n")
    fh.write(f"librepeat69_sha256={sha(LIB)}\n")
    fh.write(f"bridge_sha256={sha(BRIDGE)}\n")
    fh.write(f"compiler_sha256={sha(COMPILER)}\n")
    fh.write(f"host69_sha256={sha(PROTO + '/host69/Program.cs')}\n")
    fh.write(f"pre_ir_sha256={sha(BUILD + '/migrationawait.ll')}\n")
    fh.write(f"lowered_ir_sha256={sha(BUILD + '/migrationawait-lowered.ll')}\n")
    fh.write(f"RESULT={'PASS' if not failures else 'FAIL'} failures={failures}\n")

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
