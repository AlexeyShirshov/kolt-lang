#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 54 only (after ACT closure write).
Narrow explicit manifest: status + plan-step54-boundary + boundary/freeze
checkpoint logs + accepted step54 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample + probes, experimental compiler + transforms,
guard traces, host/inspector sources, generated C# + LLVM IR + capability,
canonical kernel.o, reproducible scripts, text logs incl. run logs and
inspect logs, first-failed verifier evidence).
Excluded: shared library liblendbuf.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist. Verifies root/HEAD/branch,
ACT-closed markers, accepted hashes, credential scan, staged/committed blob
hashes; commits locally. No candidate edits, no push/fetch/remote/tracking/
publication, no tests, no external refresh. Writes logs/commit-local-step54.log
after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step54"
HEAD_BEFORE = "458fbaa457fb2257262860fae98ac72449fd0be1"
MESSAGE = "issue-104-105 Step 54: accepted lend guard outcome slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step54-boundary.md": "d6762c2f5fb4944a4eb49dc01d38b5fb2fff08bbaed95cb661bb1c400f48a50e",
 f"{STEP_REL}/observation-step54.md": "1cbdb2b0d112f51006033f20ce54aac2dd76ada22cee1649c0fe3d199f54eeff",
 f"{STEP_REL}/do-report-step54.md": "86250c4344deae60cec8b28c49cec8a35fd322168c0cafafbc2da9db38a32450",
 f"{STEP_REL}/samples/lendguard.kolt": "9781791b454c8d3ef9c64a3f75f1484770f37e16eb84a8386ee086a373a1e630",
 f"{STEP_REL}/compiler/kolt_lend_guard.py": "d33b588445e80c6e26d74b0e3f46c699ff91c14c025e689d65e160feb1f7f679",
 f"{STEP_REL}/guard/lendguard.c": "4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806",
 f"{STEP_REL}/host/Program.cs": "905d680009c84934dbe1b4fe2be4b07f204ed4fa19b37fdac954bec6db45f8a2",
 f"{STEP_REL}/build/generated/LendGenerated.cs": "8d9dba50ac648f1c8e7b13841b6e61248d7e346504fa678a68380a1fcf20a202",
 f"{STEP_REL}/build/lendbuf.ll": "c27c42e886ee0b473942c80d0afd9e7f2a971209ae86f20b80a8ccf9bcaca972",
 f"{STEP_REL}/build/kernel.o": "60ad6e0dbaf0171b5ea547e10f434a8ea0d2e0fd674fe9b3342aba26ab983cf4",
 f"{STEP_REL}/check-report-step54-accepted.md": "81b62ae02c3e9bcce62d423d5fb62ebca593912bb7d7403bd49356544f9fb682",
 f"{STEP_REL}/check-independence-actual-runs-step54.md": "9a98e76187f2d8125050c31d840d74d908b0b12be4f750be2734ad6ecfb5d215",
 f"{STEP_REL}/retrospective-step54.md": "06ae6a2b4463497467da35f18d7f4ab3e46cf5103b0b6b71bcf2a93aa601a29c",
 f"{STEP_REL}/retrospective-step54-ready.md": "6c56dbaafcc09b0160f55ed13b410cc208c8429641a30b521bce903076288cf6",
 f"{STEP_REL}/check-receipt-step54-ready.md": "3e9489462f41976c1287c175d005edae93faf9c69735bb9fb5e6aa13402a104d",
 f"{STEP_REL}/check-packet-step54-pending-attestation.md": "be28beb112bc31a22057d6cdf2f2a8c310ed8a4fd3f3b5cb2e426a47edd7919f",
 f"{STEP_REL}/logs/verify-step54.log": "0988b0759551c9710127444801df9cdd3eaaddf35e6c77cb1feea460b802c993",
 f"{STEP_REL}/logs/compat-step54.log": "01270458a70f2fe7e1050096acfb372b1283db49709f8c0e2feb2c389be454b7",
 f"{STEP_REL}/logs/task-start-compat-step54.log": "b8dab26076067eee8c7cca9232ced9f2dc974872807b9f8de25633b62fce6022",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step54.log": "a5f14500a8ae95ce7fc8092da77f0b8cfe73689a0eb91a4657e31eecab61439d",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step54.log": "2d79772a7e383f65c5b66548699b4d6c66c8521a4d129ab3b118668f0dccae5d",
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
    for m in ("ретроспектива завершена", "record: completed", "Outcome (шаг 54): ACCEPTED", "retrospective-step54.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step54-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step54.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step54.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
