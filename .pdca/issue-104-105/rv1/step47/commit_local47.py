#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 47 only (after ACT closure write).
Narrow explicit manifest: status + plan-step47-boundary + boundary/freeze
checkpoint logs + accepted step47 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, Kolt sample +
probes, experimental compiler, bridge C support, fixture/host/inspector
sources, generated C# + LLVM IR + capability/descriptor, canonical
build/faultsync.o, reproducible scripts, text logs incl. run logs and
preserved first-failed logs, pending packet + ready receipt). Excluded:
shared library libfaultsync.so, executables/caches (build/*-out, obj/bin/
out trees, *.bc intermediates, bridge.o and other build intermediates),
__pycache__/core — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step47.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step47"
HEAD_BEFORE = "00642baf0b5dedd0f98350fd99bdc1575273cd77"
MESSAGE = "issue-104-105 Step 47: accepted ABI fault containment slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step47-boundary.md": "8fe82f79160588d1ee53143101939c9eb082ac0cdebe20e47a12836d4bbd2fa4",
 f"{STEP_REL}/observation-step47.md": "37417ef0b1a736f600c01b036c1c17eec0c5a2b2b0a97baa40a1551f5ad84c91",
 f"{STEP_REL}/do-report-step47.md": "e956bc8b947e0613d13abdca69d001307c7fa42b1bb7aa6ef6438c9c08074f4a",
 f"{STEP_REL}/samples/faultsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
 f"{STEP_REL}/compiler/kolt_fault_native.py": "2bd33590c4fa7c1bc647f8d8380c3c8a250784beb667240973ebf5d6011165ba",
 f"{STEP_REL}/bridge/bridge.c": "008c91b2e1e7fe0f07f95cfe37a42fdfcc0c33e96d5723db2c3ce60b1dfbf79d",
 f"{STEP_REL}/fixture/SyncProbe.cs": "659e28c08b3c744872ee39fcb5e3626caee1ac4e430b30f41be795c63717848d",
 f"{STEP_REL}/host/Program.cs": "a7683b422133736b94decb0a3f5743b4b6906255294bed9aebc05dcf46a13542",
 f"{STEP_REL}/build/generated/ManagedCaller.cs": "896ff2ecde99128b7f740759013cb4a66ed6866a3b18d23d7b3addec4f0035e9",
 f"{STEP_REL}/build/faultsync.ll": "ab761c705761f9f6215ad93646465bb8cc020fc7d49084150be41eeb9382a8cb",
 f"{STEP_REL}/build/faultsync.o": "feafd7cc57f5f7551b198572653a8c9f9f6be049366b4c008db5557ded8cf43f",
 f"{STEP_REL}/check-report-step47-accepted.md": "38bc8be403bd64b9a19c5a68144ceecc34651c1e50d299d22c62a7c41c134b4d",
 f"{STEP_REL}/check-independence-actual-runs-step47.md": "4d81d8b5bc3f47c8701ed1357507bf107e4653e913ce687342462ea7effdc87a",
 f"{STEP_REL}/retrospective-step47.md": "1b011a3688a369e28fd1734057f63d3dd87dccb4cf0c5ed1b0e64499f8c4650a",
 f"{STEP_REL}/retrospective-step47-ready.md": "618e69d96115156a055444b0c5dc0ea443e4c113ae2199dab178784e4ad036c0",
 f"{STEP_REL}/check-receipt-step47-ready.md": "8844216fbc4a90c1415aec129691c873ee779b86e51e9972ea3ce19257351d8c",
 f"{STEP_REL}/check-packet-step47-pending-attestation.md": "383b472592075536ef6e7b22dc1c0a47c8e4c4423c0f1f02b2a1b5b8f9e8459e",
 f"{STEP_REL}/logs/verify-step47.log": "7b7af465e91b1c15bbc76b1dbab23423e2c13aa242a16d3936220f8a0fa00ede",
 f"{STEP_REL}/logs/compat-step47.log": "9c5d642c63fe85bbb85e62d423b7f7606b6a96d3c5b6b1308916da2d36f4db96",
 f"{STEP_REL}/logs/task-start-compat-step47.log": "9a33e0a5d1d971f94adc1eb0123e894642fafee275471e484c9325bb8acf38be",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step47.log": "ac4c8b57383532282b5a17794944f947335e8ede3fd03dfa6e1d99aeee5d2a1b",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step47.log": "991c0c56edc4cb4f7a9d42c44a6c18be4ea6db24f7470ada523274389f831f3c",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/faultsync.o", "build/faultsync.ll", "build/faultsync-capability.json",
                "build/metadata-descriptor.json",
                "build/generated/ManagedCaller.cs", "build/generated/FaultGenerated.csproj"]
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
    for m in ("retrospective: complete", "record: completed", "Outcome (шаг 47): ACCEPTED", "retrospective-step47.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step47-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step47.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step47.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
