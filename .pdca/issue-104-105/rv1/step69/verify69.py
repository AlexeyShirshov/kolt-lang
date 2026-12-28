#!/usr/bin/env python3
"""Step 69 verifier: independent re-parse of the runner logs and
candidate artifacts (does not rerun the prototype). Checks identity
pins, the G1 stations (current admission vs stale refusal, hammer,
post-completion), same-slot TOKEN_CREATE binding, exact-once outcome/
cleanup of cycle 9, canonical controls, binding probes, lowered-IR
resolve-first prologues, bridge per-entry generation validation
anchors, preserved first-failed attempts, and per-step/cumulative
compat. Writes logs/verify-step69.log; exit 0 iff all checks pass."""
import datetime, hashlib, os, re, subprocess, sys

WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S39 = WT + "/.pdca/issue-104-105/rv1/step39"
STEP = WT + "/.pdca/issue-104-105/rv1/step69"
PROTO = STEP + "/proto"
LOGS = STEP + "/logs"
BUILD = STEP + "/build"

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

checks = []
def chk(label, cond, detail=""):
    checks.append((label, bool(cond), detail))
    return cond

def fld(line, key):
    m = re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return m.group(1) if m else None

def find_line(lines, prefix, key=None, val=None):
    for ln in lines:
        if ln.startswith(prefix) and (key is None or fld(ln, key) == val):
            return ln
    return ""

def read_log(name):
    p = os.path.join(LOGS, name)
    if not os.path.isfile(p):
        return None, ""
    txt = open(p, encoding="utf-8", errors="replace").read()
    m = re.search(r"^exit=(\d+)$", txt, re.M)
    return (int(m.group(1)) if m else None), txt

# ---- §1 identity pins ----
PINS = {
    S39 + "/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    S39 + "/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    S39 + "/round1-probehost/Program.cs": "f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea",
    S39 + "/build/librepeat.so": "b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987",
    PROTO + "/compiler/kolt_repeat_native.py": "a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
    PROTO + "/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
    BUILD + "/librepeat69.so": "b2311c2dcd8ac3ff3adb0d1f989776403dbdb7af6eb4dc01b8be8d3a3e6c7987",
    BUILD + "/migrationawait.ll": "09c0e30a3bcab18914e0a069bf9e45b3272f8589698b878d43b9eac44b2284fd",
}
for p, want in PINS.items():
    chk(f"pin {os.path.relpath(p, WT)}", sha(p) == want, sha(p)[:12])
chk("step69 lib byte-identical to accepted step39 fix2 lib",
    sha(BUILD + "/librepeat69.so") == sha(S39 + "/build/librepeat.so"))
chk("host69 differs from step39 probehost (g1reuse patch)",
    sha(PROTO + "/host69/Program.cs") != sha(S39 + "/round1-probehost/Program.cs"),
    sha(PROTO + "/host69/Program.cs")[:12])
scaf = open(os.path.join(LOGS, "scaffold69-identity.log"), encoding="utf-8").read() if os.path.isfile(os.path.join(LOGS, "scaffold69-identity.log")) else ""
chk("scaffold identity all identical", "failures=[]" in scaf and scaf.count("identical=True") == 9)

# ---- §2 runner summary + controls ----
rc, txt = read_log("run-summary.log")
chk("run-summary RESULT=PASS", "RESULT=PASS failures=[]" in txt)
for name in ["run-after-seed7.log", "run-obtain.log",
             "run-g1reuse-seed7.log", "run-g1reuse-seed1000.log"]:
    rc, txt = read_log(name)
    chk(f"{name} exit=0", rc == 0, f"exit={rc}")
    chk(f"{name} no CHECK_FAIL", "CHECK_FAIL" not in txt)
rc, txt = read_log("run-after-seed7.log")
rl = find_line(txt.splitlines(), "RESULT=")
chk("after control result=42 claim=1", fld(rl, "mode") == "after" and "claim=1" in rl
    and "TASK_RESULT_EXTRACT handle=1 taskId=1 completed_before_extract=True result=35" in txt)
rc, txt = read_log("run-obtain.log")
rl = find_line(txt.splitlines(), "RESULT=")
chk("obtain control Task-only", fld(rl, "mode") == "obtain" and "RESULT=OK" in rl)
rc, txt = read_log("unsupported-summary.log")
chk("binding probes exit1 no output", txt.count("exit=1") == 2 and "output_exists_after=False" in txt)

# ---- §3 G1 logs (both seeds) ----
for seed_base, exp9 in [(7, "50"), (1000, "1043")]:
    tag = f"seed{seed_base}"
    rc, txt = read_log(f"run-g1reuse-{tag}.log")
    lines = txt.splitlines()
    cyc_ok = [ln for ln in lines if ln.startswith("SEQ_CYCLE_OK ")]
    chk(f"{tag} 9 cycles OK", len(cyc_ok) == 9)
    cyc1 = next((ln for ln in cyc_ok if fld(ln, "cycle") == "1"), "")
    cyc9 = next((ln for ln in cyc_ok if fld(ln, "cycle") == "9"), "")
    chk(f"{tag} cycle1 closed gen1", fld(cyc1, "generation") == "1" and fld(cyc1, "token") == "0x8"
        and fld(cyc1, "result") == str(seed_base + 35) and fld(cyc1, "liveAfter") == "0")
    chk(f"{tag} cycle9 result/claim", fld(cyc9, "result") == exp9 and fld(cyc9, "claim") == "1"
        and fld(cyc9, "resume_count") == "1" and fld(cyc9, "origin") == "1"
        and fld(cyc9, "generation") == "9" and fld(cyc9, "token") == "0x48")
    cl1 = find_line(lines, "SEQ_CLEANUP ", "cycle", "1")
    chk(f"{tag} cycle1 cleanup released once", fld(cl1, "tokenRelease") == "1/0" and fld(cl1, "destroys") == "2")
    tc = [ln for ln in lines if ln.startswith("TOKEN_CREATE ")]
    tc1 = next((ln for ln in tc if fld(ln, "generation") == "1"), "")
    tc9 = next((ln for ln in tc if fld(ln, "generation") == "9"), "")
    chk(f"{tag} same slot TOKEN_CREATE ptr/slot", bool(tc1) and fld(tc1, "token") == fld(tc9, "token")
        and fld(tc1, "slot") == "0" and fld(tc9, "slot") == "0"
        and fld(tc1, "handle") == "0x8" and fld(tc9, "handle") == "0x48",
        f"{fld(tc1,'token')} vs {fld(tc9,'token')}")
    admit1 = find_line(lines, "G1_CURRENT_ADMIT_1 ")
    refuse1 = find_line(lines, "G1_STALE_REFUSE_1 ")
    admit2 = find_line(lines, "G1_CURRENT_ADMIT_2 ")
    hammer = find_line(lines, "G1_HAMMER ")
    postc = find_line(lines, "G1_STALE_POSTCOMPLETE ")
    cleanup9 = find_line(lines, "SEQ_CLEANUP ", "cycle", "9")
    chk(f"{tag} ADMIT_1 current admitted", fld(admit1, "resolvedNonNull") == "True"
        and fld(admit1, "genQuery") == "9" and fld(admit1, "ownershipState") == "0"
        and fld(admit1, "isRetired") == "0" and fld(admit1, "childMatchesYield") == "True"
        and fld(admit1, "curTaskStatus") == "WaitingForActivation")
    chk(f"{tag} REFUSE_1 stale refused no disclosure", fld(refuse1, "genQuery") == "-1"
        and fld(refuse1, "isRetired") == "-1" and fld(refuse1, "retiredClaim") == "-1"
        and fld(refuse1, "ownershipState") == "-1" and fld(refuse1, "resolved") == "0x0")
    chk(f"{tag} REFUSE_1 stale entries refused", fld(refuse1, "tryResume") == "-1"
        and fld(refuse1, "closeForTeardown") == "-1" and fld(refuse1, "releaseResume") == "0"
        and fld(refuse1, "waitResumeDone") == "-1" and fld(refuse1, "tokenRelease") == "0"
        and fld(refuse1, "resume") == "-2147483648" and fld(refuse1, "ack") == "-2147483648")
    chk(f"{tag} REFUSE_1 live op untouched", fld(refuse1, "afterClaim") == "0"
        and fld(refuse1, "afterOutcome") == "0" and fld(refuse1, "afterAcked") == "0"
        and fld(refuse1, "afterResumeCount") == "0" and fld(refuse1, "liveTokensAfter") == "1"
        and fld(refuse1, "ownershipActiveAfter") == "1" and fld(refuse1, "parentDone") == "0"
        and fld(refuse1, "childDone") == "0" and fld(refuse1, "curGenQueryAfter") == "9")
    chk(f"{tag} ADMIT_2 current re-admitted same resolve", fld(admit2, "sameResolvedAsAdmit1") == "True"
        and fld(admit2, "genQuery") == "9" and fld(admit2, "ownershipState") == "0")
    chk(f"{tag} HAMMER 300x12 refused second thread", fld(hammer, "iterations") == "300"
        and fld(hammer, "joined") == "True" and fld(hammer, "hammerOsTid") != fld(hammer, "loopOsTid")
        and all(fld(hammer, k) == "300" for k in
                ["resumeRefused", "ackRefused", "tryRefused", "closeRefused", "releaseResumeRefused",
                 "waitRefused", "tokenRelease0", "genMinus1", "ownStateMinus1", "isRetiredMinus1",
                 "retiredClaimMinus1", "resolveNull"])
        and fld(hammer, "afterClaim") == "0" and fld(hammer, "liveTokensAfter") == "1")
    chk(f"{tag} POSTCOMPLETE stale refused after outcome", fld(postc, "resume") == "-2147483648"
        and fld(postc, "ack") == "-2147483648" and fld(postc, "tokenRelease") == "0"
        and fld(postc, "closeForTeardown") == "-1" and fld(postc, "tryResume") == "-1"
        and fld(postc, "genQuery") == "-1" and fld(postc, "ownershipState") == "-1"
        and fld(postc, "curResult") == exp9 and fld(postc, "curClaim") == "1"
        and fld(postc, "liveTokens") == "1" and fld(postc, "ownershipActive") == "0")
    chk(f"{tag} cleanup9 exactly once", fld(cleanup9, "destroys") == "2"
        and fld(cleanup9, "tokenRelease") == "1/0" and fld(cleanup9, "liveTokensAfter") == "0"
        and fld(cleanup9, "retiredClaim") == "1")
    def idx_of(prefix, key=None, val=None):
        for i, ln in enumerate(lines):
            if ln.startswith(prefix) and (key is None or fld(ln, key) == val):
                return i
        return -1
    i_a1, i_r1 = idx_of("G1_CURRENT_ADMIT_1 "), idx_of("G1_STALE_REFUSE_1 ")
    i_a2, i_h = idx_of("G1_CURRENT_ADMIT_2 "), idx_of("G1_HAMMER ")
    i_res, i_pc = idx_of("SEQ_RESUMED ", "cycle", "9"), idx_of("G1_STALE_POSTCOMPLETE ")
    i_cl = idx_of("SEQ_CLEANUP ", "cycle", "9")
    i_13 = next((i for i, ln in enumerate(lines) if i > i_a1 and "RESUME_TRACE stage=13" in ln), -1)
    chk(f"{tag} station ordering", 0 <= i_a1 < i_13 < i_r1 < i_a2 < i_h < i_res < i_pc < i_cl,
        f"{i_a1}<{i_13}<{i_r1}<{i_a2}<{i_h}<{i_res}<{i_pc}<{i_cl}")
    n13 = sum(1 for ln in lines if "RESUME_TRACE stage=13" in ln)
    chk(f"{tag} stage13 count>=606", n13 >= 606, f"n13={n13}")
    for pat, want in [("OWNERSHIP_RESUME_STALE_REFUSED", 301),
                      ("OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED", 301),
                      ("OWNERSHIP_RESUME_RELEASE_STALE_REFUSED", 300),
                      ("OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED", 300)]:
        cnt = sum(1 for ln in lines if pat in ln)
        chk(f"{tag} {pat}>={want}", cnt >= want, f"count={cnt}")
    result = find_line(lines, "RESULT=")
    chk(f"{tag} RESULT g1reuse 9/9", result.startswith("RESULT=OK ")
        and fld(result, "mode") == "g1reuse" and fld(result, "cycles") == "9"
        and fld(result, "bridgeTokenCreate") == "9" and fld(result, "bridgeTokenRelease") == "9"
        and fld(result, "liveTokens") == "0")
    # exactly one TASK_RESULT_EXTRACT for cycle 9's task (handle from SEQ_YIELD cycle 9)
    y9 = find_line(lines, "SEQ_YIELD ", "cycle", "9")
    h9 = fld(y9, "handle")
    n_ext = sum(1 for ln in lines if ln.startswith("TASK_RESULT_EXTRACT") and fld(ln, "handle") == h9)
    chk(f"{tag} exactly one result extract for cycle9 handle", n_ext == 1, f"handle={h9} extracts={n_ext}")

# ---- §4 lowered IR resolve-first prologues ----
lowered = open(BUILD + "/migrationawait-lowered.ll", encoding="utf-8").read()
for entry in ["@kolt_resume_token", "@kolt_token_ack_yield"]:
    m = re.search(rf"define i32 {re.escape(entry)}\(i8\* %hnd\) \{{(.*?)\n\}}", lowered, re.S)
    body = m.group(1) if m else ""
    first_call = re.search(r"call [^@]*@(\w+)", body)
    chk(f"IR {entry} resolve is first call", bool(first_call) and first_call.group(1) == "kolt_clr_token_resolve_handle",
        first_call.group(1) if first_call else "none")
    chk(f"IR {entry} stale block traces+INT_MIN before live check",
        "stale.gen:" in body and "kolt_clr_token_stale_trace" in body
        and body.index("stale.gen:") < body.index("live.check:")
        and "ret i32 -2147483648" in body.split("stale.gen:")[1].split("live.check:")[0])
    chk(f"IR {entry} no frame gep before live.check",
        "getelementptr" not in body.split("live.check:")[0].split("stale.gen:")[0])

# ---- §5 bridge per-entry generation validation anchors ----
bridge = open(PROTO + "/bridge/bridge.c", encoding="utf-8").read()
anchors = {
    "resolve_handle": "kolt_clr_token_resolve_handle",
    "live_for_presented gen compare": "g_live_records[idx].generation == gen",
    "ownership gen match helper": "kolt_token_presented_ownership_gen_matches",
    "try_resume stale refused": "OWNERSHIP_RESUME_STALE_REFUSED",
    "close stale refused": "OWNERSHIP_TEARDOWN_CLOSE_STALE_REFUSED",
    "wait stale refused": "OWNERSHIP_TEARDOWN_WAIT_STALE_REFUSED",
    "release_resume stale refused": "OWNERSHIP_RESUME_RELEASE_STALE_REFUSED",
    "release gen check": "(!is_handle || g_live_records[idx2].generation == dgen)",
    "generation_of mismatch -1": "if (is_handle_gen && gen != presented_gen)",
    "is_retired gen compare": "g_live_records[live_idx].generation == gen",
    "stale trace stage13": "RESUME_TRACE stage=13",
}
for label, needle in anchors.items():
    chk(f"bridge anchor: {label}", needle in bridge)

# ---- §6 preserved first-failed attempts ----
ff1 = os.path.join(LOGS, "first-failed", "metadata-blob-compare.log")
chk("first-failed metadata attempt preserved", os.path.isfile(ff1)
    and "fixture_cancel_matches_descriptor=False" in open(ff1, encoding="utf-8").read())
rc, txt = read_log("run-summary.log")
chk("run-summary present", rc is None and "RESULT=PASS" in txt)

# ---- §7 compat (recomputed) ----
def git(*args):
    p = subprocess.run(["git", *args], cwd=WT, capture_output=True, text=True)
    return [ln for ln in p.stdout.splitlines() if ln.strip()]
working = git("diff", "--name-only", "bdb5f420d051372527ac1b06c25d3a796aef533f")
chk("per-step working delta confined .pdca/", all(p.startswith(".pdca/") for p in working),
    f"paths={len(working)} {working[:3]}")
cum = git("diff", "--name-only", "a35bd10c25993937e578e981adc92c2c908fc7a4",
          "bdb5f420d051372527ac1b06c25d3a796aef533f")
chk("cumulative a35..HEAD confined .pdca/", all(p.startswith(".pdca/") for p in cum),
    f"paths={len(cum)}")

passed = sum(1 for _, ok, _ in checks if ok)
with open(os.path.join(LOGS, "verify-step69.log"), "w", encoding="utf-8") as fh:
    fh.write(f"# verify step69 recorded_utc={now()}\n")
    for label, ok, detail in checks:
        fh.write(f"{'PASS' if ok else 'FAIL'} {label} {detail}\n")
    fh.write(f"RESULT {passed}/{len(checks)} {'PASS' if passed == len(checks) else 'FAIL'}\n")
    fh.write(f"librepeat69_sha256={sha(BUILD + '/librepeat69.so')}\n")
    fh.write("note: verifier re-parses persisted logs/artifacts only; prototype not rerun\n")
for label, ok, detail in checks:
    if not ok:
        print(f"FAIL {label} {detail}")
print(f"verify {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
