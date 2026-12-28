#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 50 only (after ACT closure write).
Narrow explicit manifest: status + plan-step50-boundary + boundary/freeze
checkpoint logs + accepted step50 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample + probes, experimental compiler, guard +
kernel_trace C support, host/inspector sources, generated C# + LLVM IR +
capability, canonical kernel.o, reproducible scripts, text logs incl. run
logs, inspect logs and first-failed verifier log).
Excluded: shared library liblendbuf.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist. Verifies root/HEAD/branch,
ACT-closed markers, accepted hashes, credential scan, staged/committed blob
hashes; commits locally. No candidate edits, no push/fetch/remote/tracking/
publication, no tests, no external refresh. Writes logs/commit-local-step50.log
after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step50"
HEAD_BEFORE = "21aa14fbe64e5bdd21ba8519b5a327b1c47e5c91"
MESSAGE = "issue-104-105 Step 50: accepted acquire-denied ordinary caller slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step50-boundary.md": "0a38a71ff3d97a597213ec0a43f3c3d334bf30eecb32ef6d6f7448fb5b246b86",
 f"{STEP_REL}/observation-step50.md": "f7ef91c2d82820ee1b934e61f179c5031b1168b98ba956f93dc14795f56f61c5",
 f"{STEP_REL}/do-report-step50.md": "cb433e1fbd5a005c54b10de98a2df851840c85e013e9497f99b4f7ed687d9014",
 f"{STEP_REL}/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
 f"{STEP_REL}/compiler/kolt_denied.py": "77e5f1c501433e578f773ddb14cda28b0f8c173bb06e01b211c746e0f42f96bc",
 f"{STEP_REL}/guard/lendguard.c": "4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806",
 f"{STEP_REL}/guard/kernel_trace.c": "e3de88382055c68467d1ab53c9a5f84b7b8aad50bc7d1f90fa2d738d60c8e1d1",
 f"{STEP_REL}/host/Program.cs": "fda3d9e1fb56a249d488edeaf8b5a6f9436b3b34207c805529ba3b0057e44f88",
 f"{STEP_REL}/build/generated/LendGenerated.cs": "bb9172bf81b5e1a726d722c94fc982ba3347a7f639f845b019808035c80e283f",
 f"{STEP_REL}/build/lendbuf.ll": "fc92c03c7504a4323a091d413aeb88559be8f0b6be323a08f4e2a2657d466048",
 f"{STEP_REL}/build/kernel.o": "2fe2ae4641abe6fda13ada39ed55f9da4b457949658e4e132b2e219112284f0d",
 f"{STEP_REL}/check-report-step50-accepted.md": "baa841c11349acb55fe6c6dd6f1d3e67adf4da53aa72ca86f289e7c447789930",
 f"{STEP_REL}/check-independence-actual-runs-step50.md": "bc198b6edaaa5c963e027b680786796fd499a0b1523411c6ad782dba7eac962d",
 f"{STEP_REL}/retrospective-step50.md": "ab026753b94b9beb013909f57e8fe4a9c8dfd336f3729568bfe1033594ffd180",
 f"{STEP_REL}/retrospective-step50-ready.md": "050b873b6fe896899fae1fe45d67437cf3ea5b8ca51bf417477c9fc9f511255b",
 f"{STEP_REL}/check-receipt-step50-ready.md": "62c2047cb544d2c75faad8af4351b7d532f09c23e7cbe2654d6acefc4b246172",
 f"{STEP_REL}/check-packet-step50-pending-attestation.md": "405941822d3caf4ddebbad2ca3688c5ae920172d7b6883bf8e4d2df79c1a61e9",
 f"{STEP_REL}/logs/verify-step50.log": "1b8fc6696f15eb9a55988474c5841faeb996820881c6a71cbd91f6b71a8c096d",
 f"{STEP_REL}/logs/compat-step50.log": "31541388ec58dceb65a7ee9b8500800ea1c40b1749d7a335e9049b074c44360c",
 f"{STEP_REL}/logs/task-start-compat-step50.log": "32e7541325867dd3cf2aa85a7443c2610020ad35d46c421c1805f0433c06ae7d",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step50.log": "ede3ff0c00f15abf01620730814be685ff1f488ae9483f295003306f13fa718b",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step50.log": "4ad29a906b94f46e91a9920687f496b95f2299d295c06a83386dd0ceec1d9c45",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/kernel.o", "build/lendbuf.ll", "build/lendbuf-capability.json",
                "build/generated/LendGenerated.cs", "build/generated/LendGenerated.csproj"]
def git(args, check=True):
    p = subprocess.run(["git"] + args, cwd=WT, capture_output=True)
    if check and p.returncode != 0:
        print(f"git {' '.join(args)} FAILED exit={p.returncode} stderr={p.stderr.decode(errors='ignore').strip()}"); sys.exit(1)
    return p
def gitt(args):
    return git(args).stdout.decode().strip()
def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()
def sha_file(rel):
    return sha_bytes(open(os.path.join(WT, rel), "rb").read())
def main():
    out_lines = []
    def log(*a):
        s = " ".join(str(x) for x in a)
        out_lines.append(s)
        print(s)
    assert gitt(["rev-parse", "--show-toplevel"]) == WT
    assert gitt(["rev-parse", "HEAD"]) == HEAD_BEFORE
    assert gitt(["branch", "--show-current"]) == "experiment/104-105-native-async"
    status_text = open(os.path.join(WT, STATUS_REL), encoding="utf-8").read()
    for m in ("ретроспектива готова к сохранению", "record: completed", "Outcome (шаг 50): ACCEPTED", "retrospective-step50.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step50-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step50.log"}
    excluded = set()
    for dirpath, dirnames, filenames in os.walk(os.path.join(WT, STEP_REL)):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", "obj", "bin", "out", "build") and not d.endswith("-out")]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, WT).replace(os.sep, "/")
            if fn.startswith("core") or fn.endswith(".core"):
                excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full):
                excluded.add(rel); continue
            if fn.endswith(EXCLUDE_EXT):
                excluded.add(rel); continue
            manifest.add(rel)
    for extra in BUILD_EXTRAS:
        manifest.add(f"{STEP_REL}/{extra}")
    manifest = sorted(manifest)
    for rel in manifest:
        data = open(os.path.join(WT, rel), "rb").read()
        is_obj = rel.endswith(".o")
        if data[:4] == b"\x7fELF" and not is_obj:
            print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")):
            print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"):
            print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/obj/" in rel:
            print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
        if not is_obj:
            text = data.decode("utf-8", errors="ignore")
            for pat in CRED:
                if pat.search(text):
                    print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    log(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
    for rel in sorted(excluded):
        log(f"  EXCLUDED {rel}")
    for rel in manifest:
        log(f"  {rel} sha256={sha_file(rel)}")
    pre = gitt(["diff", "--cached", "--name-only"]).split()
    if pre:
        print(f"HOLD: pre-staged paths exist: {pre}"); return 1
    git(["add", "-f", "--"] + manifest)
    staged = sorted(gitt(["diff", "--cached", "--name-only"]).split())
    if staged != manifest:
        print(f"HOLD: staged != manifest\nstaged={staged}\nmanifest={manifest}"); git(["reset", "-q"]); return 1
    for rel in manifest:
        blob = git(["show", ":" + rel]).stdout
        if sha_bytes(blob) != sha_file(rel):
            print(f"HOLD: staged blob != working {rel}"); git(["reset", "-q"]); return 1
    log("staged_blobs_verified=all")
    p = subprocess.run(["git", "commit", "-m", MESSAGE], cwd=WT, capture_output=True, text=True)
    log(f"commit_exit={p.returncode}")
    log(p.stdout.strip())
    if p.returncode != 0:
        print(p.stderr.strip()); return p.returncode
    new_head = gitt(["rev-parse", "HEAD"])
    committed = sorted(gitt(["show", "--name-only", "--format=", "HEAD"]).split())
    if committed != manifest:
        print(f"HOLD: committed != manifest\ncommitted={committed}"); return 1
    for rel in manifest:
        blob = git(["show", f"HEAD:{rel}"]).stdout
        if sha_bytes(blob) != sha_file(rel):
            print(f"HOLD: committed blob != accepted working {rel} sha={sha_bytes(blob)}"); return 1
    log("committed_blobs_verified=all")
    tracked = git(["status", "--porcelain=v1", "--untracked-files=no"]).stdout.decode()
    full = git(["status", "--porcelain=v1"]).stdout.decode()
    log(f"new_head={new_head}")
    log(f"committed_count={len(committed)}")
    log(f"tracked_porcelain={'CLEAN' if tracked.strip() == '' else tracked!r}")
    log(f"full_porcelain_lines={len([ln for ln in full.splitlines() if ln.strip()])}")
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step50.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
