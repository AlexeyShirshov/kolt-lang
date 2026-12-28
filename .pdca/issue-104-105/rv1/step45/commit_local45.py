#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 45 only (after ACT closure write).
Narrow explicit manifest: status + plan-step45-boundary + boundary/freeze
checkpoint logs + accepted step45 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, timing/classify/
inspector/calibrator sources, kernels+stamp, canonical build/kernel.o +
build/kernel_classify.o, reproducible scripts, all text logs incl. runsA/
runsB text evidence and preserved first-failed logs, pending packet +
ready receipt). Excluded: shared libraries (libsyncbase45.so,
libgcprog45.so), build executables/caches (build/*-out, obj/bin/out trees,
*.opt.bc, raw.nettrace/points.bin binaries), __pycache__/core/secrets —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step45"
HEAD_BEFORE = "b0e56ada0a60f536feee31d1c1eaeedc534a9bf2"
MESSAGE = "issue-104-105 Step 45: accepted batch crossover measurement (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step45-boundary.md": "236480ab07b09e431c0857904a014f9f44811e673a183b7cf5df20179dfbc5c2",
 f"{STEP_REL}/observation-step45.md": "6edeaffaf622c5c4247ed57b654665df7252539e9d341aa9b90f0ff3ac995302",
 f"{STEP_REL}/do-report-step45.md": "12a8b848f7712fc7ac9d0a43123ca28dbd92a9b236f5e3cbe3717a27eb53dd2d",
 f"{STEP_REL}/src/kernel.ll": "a2b3163c936971918fbce9a85384017bee9bdba9515d03511361eb5483c1f0ff",
 f"{STEP_REL}/src/kernel-stamped.ll": "3243b801ebac3a10967d64c222db74727fd32fd41fa159532bfba06b3da5bdd8",
 f"{STEP_REL}/timing/Program.cs": "7443967ab2b72f8cdd225d46edb3d113001138d0787380d97a3ee150571a8fd3",
 f"{STEP_REL}/classify/Program.cs": "432a2dcbb36855da0bd976a3cbdf5af7a1283e961f0658db4e5efb255b489ed3",
 f"{STEP_REL}/build/kernel.o": "fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92",
 f"{STEP_REL}/build/kernel_classify.o": "f67bc6e4604854e9af24d127e589064bd52febb6b1942b94499f859cebf7bbcc",
 f"{STEP_REL}/check-report-step45-accepted.md": "a98cb165260aeb94329755b1eef8804719e9905048d4a4e4383df64411e6d965",
 f"{STEP_REL}/check-independence-actual-runs-step45.md": "f5098764154241fe76de9eabd0976dcba1d04c9c3a64af36330b94fdbbc85889",
 f"{STEP_REL}/retrospective-step45.md": "4cb0d063c285d1a77232dec68e827407b1600311c7e7aa20427fa39f2c671cf3",
 f"{STEP_REL}/retrospective-step45-ready.md": "bcce8d96dc35c54fda624c38d2b8ef9e740041553daec2d5e4347d8e5dda5f26",
 f"{STEP_REL}/check-receipt-step45-ready.md": "c7aa24fb52af8fb7dd87ce0fa114fadae6d992bcfcf45cc4833d6df71de2084a",
 f"{STEP_REL}/check-packet-step45-pending-attestation.md": "48dd9e716f9cc0b5fb83d7f4ca68a356214276f6f787ec6331dd19f316a244f4",
 f"{STEP_REL}/logs/verify-step45.log": "f7080cac4a1e906fa61919692e0ccfca811561486c75d678b5c9a35a79baa444",
 f"{STEP_REL}/logs/analysis45-timing.json": "f5efdd0e28e46880ec10f409228be648d6e04c2887f71c685d67da05075725df",
 f"{STEP_REL}/logs/analysis45-classify.json": "9a4b7adf79ba6a2d380b1c3cf1167e2b15e203f0fec3aef51c74daf3cfd9ee47",
 f"{STEP_REL}/logs/compat-step45.log": "d9ce54ec896267eaf3a6284f6133267087a03c470c47f302dd97556f0d7d7bdb",
 f"{STEP_REL}/logs/task-start-compat-step45.log": "1db48d12c6da8dcc68c19c6fec7dd0f15bc92a7a5d97277cce66dc1c64913268",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step45.log": "8fdf86892492a89adc641dabf56f0c6d1ac6260f23827339eeaaa4daa83eb998",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step45.log": "7b7cd6e7f441fbb68e0691cf7e6b33081e7a5b5193d8678a221a9f7ca1fee0d7",
}
EXCLUDE_NAMES = {"libsyncbase45.so", "libgcprog45.so", "kernel.opt.bc", "kernel-stamped.opt.bc"}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/kernel.o", "build/kernel_classify.o"]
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
    assert gitt(["rev-parse", "--show-toplevel"]) == WT
    assert gitt(["rev-parse", "HEAD"]) == HEAD_BEFORE
    assert gitt(["branch", "--show-current"]) == "experiment/104-105-native-async"
    status_text = open(os.path.join(WT, STATUS_REL), encoding="utf-8").read()
    for m in ("ретроспектива шага 45 завершена", "record: completed", "Outcome (шаг 45): ACCEPTED", "retrospective-step45.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step45-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step45.log"}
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
            if fn in EXCLUDE_NAMES or fn.endswith(EXCLUDE_EXT):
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
    print(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
    for rel in sorted(excluded):
        print(f"  EXCLUDED {rel}")
    for rel in manifest:
        print(f"  {rel} sha256={sha_file(rel)}")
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
    print("staged_blobs_verified=all")
    p = subprocess.run(["git", "commit", "-m", MESSAGE], cwd=WT, capture_output=True, text=True)
    print(f"commit_exit={p.returncode}"); print(p.stdout.strip())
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
    print("committed_blobs_verified=all")
    tracked = git(["status", "--porcelain=v1", "--untracked-files=no"]).stdout.decode()
    full = git(["status", "--porcelain=v1"]).stdout.decode()
    print(f"new_head={new_head}")
    print(f"committed_count={len(committed)}")
    print(f"tracked_porcelain={'CLEAN' if tracked.strip() == '' else tracked!r}")
    print(f"full_porcelain_lines={len([ln for ln in full.splitlines() if ln.strip()])}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
