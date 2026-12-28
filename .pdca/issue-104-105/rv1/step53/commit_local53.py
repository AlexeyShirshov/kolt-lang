#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 53 only (after ACT closure write).
Narrow explicit manifest: status + plan-step53-boundary + boundary/freeze
checkpoint logs + accepted step53 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample + probes, experimental compiler + transform/
diag helpers, guard traces, host/inspector sources, generated C# + LLVM IR +
capability, canonical kernel.o, reproducible scripts, text logs incl. run
logs and inspect logs, first-failed verifier evidence).
Excluded: shared library liblendbuf.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist. Verifies root/HEAD/branch,
ACT-closed markers, accepted hashes, credential scan, staged/committed blob
hashes; commits locally. No candidate edits, no push/fetch/remote/tracking/
publication, no tests, no external refresh. Writes logs/commit-local-step53.log
after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step53"
HEAD_BEFORE = "1b1ce0c765e951dd3af8ae78e82e29e76efbcece"
MESSAGE = "issue-104-105 Step 53: accepted lend outcome slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step53-boundary.md": "237bb7dd0d71b9dd646ec34274aa1aba5c2617d5d2ab46f517c48f6bc9550698",
 f"{STEP_REL}/observation-step53.md": "495d4356c5c3ce8567b7f9d581be2a64019865f647346d225267ca28e35da5b5",
 f"{STEP_REL}/do-report-step53.md": "9d16a3052bd710d7c1ac975bda1daafae3f0545b3c1d205e5367fb7910ec2dc1",
 f"{STEP_REL}/samples/lendoutcome.kolt": "b75ebe16930037a4efc7abb2dc4cc5448896f38edd6fe5baeaf66df8ec1fee4c",
 f"{STEP_REL}/compiler/kolt_lend_outcome.py": "35fbfaf444a3613b0967d5b038d86478ac3866ced43a6174ae4a2757fd93f5e2",
 f"{STEP_REL}/guard/lendguard.c": "4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806",
 f"{STEP_REL}/host/Program.cs": "5e92064b0f7870a281a9b34d4741ecf734b8b6fd48e013f3a1c067c86070d14f",
 f"{STEP_REL}/build/generated/LendGenerated.cs": "e71cf739c722015fa14c31fa344b908441b71c049cd8901f19fa83b05b01b334",
 f"{STEP_REL}/build/lendbuf.ll": "9963725a4e228ca77b4b8260e34ec4c16e5bb77ef903ea3dd6783fa48eb0d7ba",
 f"{STEP_REL}/build/kernel.o": "0522eab27d198f519fc4273403d31b61d324fe6703c655f0b855206cdd2ca94c",
 f"{STEP_REL}/check-report-step53-accepted.md": "7604722053c3d39f3320b47182475b89e330396761484d96ea4d6d0b055e22aa",
 f"{STEP_REL}/check-independence-actual-runs-step53.md": "5382375648229c9ca05055746ea234a1451986506ac8af40bca38b9bfc1b9eb2",
 f"{STEP_REL}/retrospective-step53.md": "3dc6a615101955c08756d0f18611ce87518f4eb4ec37d89a6da03db4eb7ec0a5",
 f"{STEP_REL}/retrospective-step53-ready.md": "01390d3fd3286eca0babe69c1aaa44226bf8ad6c9e45edf01aa299a6e39638ae",
 f"{STEP_REL}/check-receipt-step53-ready.md": "1050bfa08a817b0c6adaad653d47f2676637d6cdcfe9e1acb8dfa070946cbee4",
 f"{STEP_REL}/check-packet-step53-pending-attestation.md": "dbade878b6a9783a7813803bbde353c7a82d67cb23b6f0bd5881f4a3974561e3",
 f"{STEP_REL}/logs/verify-step53.log": "201ce0b7fc1dcbcfd4d30ba2dc51535a0b137c57bc85c3316458fd059089bab6",
 f"{STEP_REL}/logs/compat-step53.log": "2c69704c2e72e34e6b912263fd97b4e7c6841f31696cfff7c0e8cbaa2854e218",
 f"{STEP_REL}/logs/task-start-compat-step53.log": "bb4635d8947014f8f34eb90b124561c43cca341336ee9ebb97df5d95f0e085f6",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step53.log": "e4c448108b4884a0cc5e09453828ce53ed4ec46aad15ae61833292e81e274196",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step53.log": "fb5fafcd711d9096023198d7d89ae963322ee9da84997b74729e65dd8d7cd994",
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
    for m in ("ретроспектива завершена", "record: completed", "Outcome (шаг 53): ACCEPTED", "retrospective-step53.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step53-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step53.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step53.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
