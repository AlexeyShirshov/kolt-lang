#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 55 only (after ACT closure write).
Narrow explicit manifest: status + plan-step55-boundary + boundary/freeze/
round1 checkpoint logs + accepted step55 paths (observation/do-report final,
CHECK r1+accepted, independence, retrospective ready+pinned, ready/recheck
receipts, pending packets, Kolt sample + probes, experimental compiler +
transforms, bridge, host/inspector/fixture sources, canonical
migrationawait.o + LLVM IR + capability, reproducible scripts incl.
round-1 harness, text logs incl. run logs and first-failed evidence).
Excluded: shared library libasyncoutcome.so, executables/caches
(build/*-out, obj/bin/out trees, *.bc and other build intermediates),
__pycache__/core — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, staged/committed blob hashes; commits locally. No candidate edits,
no push/fetch/remote/tracking/publication, no tests, no external refresh.
Writes logs/commit-local-step55.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step55"
HEAD_BEFORE = "340ee364e5071c4224edfe8a66e776a3b8b6746d"
MESSAGE = "issue-104-105 Step 55: accepted async outcome slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step55-boundary.md": "d164d8653ee2c43406e62939fd6f2d85abeddf745230c46e1f469e79e20f0a90",
 f"{STEP_REL}/observation-step55.md": "5a40eea03cbc9b39ed5c148b10e7953b209ab718128e16c64928a55b8802be9d",
 f"{STEP_REL}/do-report-step55.md": "5253bd648680862e4ee1e012620d46e8170424fa1b581e18c9831eb352efad6e",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_async_outcome.py": "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf",
 f"{STEP_REL}/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
 f"{STEP_REL}/host/Program.cs": "fce6d23cd07a1dff8809d6bc1be60cd0b4ba4cacfd4ce2825fefa0feb074d7e4",
 f"{STEP_REL}/build/migrationawait.ll": "eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "7b5ef7113de5471844653f6ecbc650ff777bbe2c0cbd80ba4866199ba579d1d5",
 f"{STEP_REL}/build/migrationawait.o": "cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5",
 f"{STEP_REL}/check-report-step55-r1.md": "9ad69f435a631b869abba0b16faea4acdebea9bbe5e5fc396c77fe8b5cd1c6fc",
 f"{STEP_REL}/check-report-step55-accepted.md": "4ae4309ba9307dda04727f6681b0eb25c0d79dc6e6714cd3d39bad389148cbc2",
 f"{STEP_REL}/check-independence-actual-runs-step55.md": "8cd284eeba065eb46de87588db498c926a360b1840e1379f0f7eaa971c6ad63a",
 f"{STEP_REL}/retrospective-step55.md": "f9666ed59c927c65bb9b9f12943600bea18b9c59fa033ec3c2bf35658b2a3877",
 f"{STEP_REL}/retrospective-step55-ready.md": "670cb7f2d2c4008bf79b3b3e7d23428c58fe5d674a966b3071c70a4780d6418f",
 f"{STEP_REL}/check-receipt-step55-ready.md": "78f4ada66d919b03e586d3ac4316a2d4e03a8b3637797df43803af4c59b86ecf",
 f"{STEP_REL}/check-receipt-step55-recheck-ready.md": "2bb1d357aeefc1f8c9d4175b23808cc5bb5d7030eaf46dd37cb95cd9f32566f6",
 f"{STEP_REL}/check-packet-step55-pending-attestation.md": "1319d694d6f3b1d61968e0a94d8d236caa106f02bf54f75249ae3b2c04490ea6",
 f"{STEP_REL}/check-packet-step55-recheck-pending-attestation.md": "a1952efc18e59db326f8b9dd80d0800b243ee3097fb06aaaedb8147c623ba43a",
 f"{STEP_REL}/logs/verify-step55.log": "1f066d87c528038e14c0b2362204c51820c68a19c4934931325e8251b1118c29",
 f"{STEP_REL}/evidence-round1/logs/verify-round1-step55.log": "d362063321198688c458c3b990b13b58d7dbe0c2992424fc4b8d1aea0ef426cd",
 f"{STEP_REL}/logs/compat-step55.log": "68c40e623b8ca3203feac580ebcc96e4f3c4fb821d471e5aa8a5c9a67fd1eedd",
 f"{STEP_REL}/logs/task-start-compat-step55.log": "d1670ab3147bd1c48602ddb76c184c438765ddddea10744e1781c8604645ca8f",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step55.log": "a2b969212306705853f0fb89f6ed68f2d5560c39ffdcca7fab602165d07fe017",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step55.log": "62f09e3e11a93eb14617914829dbc16653536aa09b7b4c072519045f03f75cb9",
 f"{STEP_REL}/evidence-round1/logs/external-checkpoint-copy-round1-step55.log": "209b3bb11257a3ea0d341e5d6c6579c67c33ff61dbfec9f73caa1377f5a62aac",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/migrationawait.o", "build/migrationawait.ll", "build/migrationawait-lowered.ll",
                "build/async-capability.json"]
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
    for m in ("ретроспектива готова к сохранению", "record: completed", "Outcome (шаг 55): ACCEPTED", "retrospective-step55.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step55-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step55.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step55.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
