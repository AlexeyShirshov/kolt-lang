#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 56 only (after ACT closure write).
Narrow explicit manifest: status + plan-step56-boundary + boundary/freeze
checkpoint logs + accepted step56 paths (observation/do-report, CHECK
accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample, experimental compiler, bridge,
host-handoff/host csprojs/inspector/fixture sources, canonical
migrationawait.o + LLVM IR + capability, reproducible scripts, text
logs incl. four target runs, controls and first-failed evidence).
Excluded: shared library, executables/caches (build/*-out, obj/bin/out
trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step56.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step56"
HEAD_BEFORE = "ffeb25ab1bf4f48fa2e885c033b6979a33c86ba8"
MESSAGE = "issue-104-105 Step 56: accepted early-payload slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step56-boundary.md": "af9b28f3738f6e2977394e96e03bd198f5953f8134674acf7e1900844fcbce4a",
 f"{STEP_REL}/observation-step56.md": "16bdea24dd1eb65132417637957b528ed88bb0de31b7b3adbf03fa291a649e2a",
 f"{STEP_REL}/do-report-step56.md": "53e5c8895676e1ff565804aacf658a4ac0767118dddb25e0b2b695b58bd2e965",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_async_outcome.py": "4ba95a387d036d56cc1777fc1a8b836078348775c061bf7ecf9eed4128d6ecbf",
 f"{STEP_REL}/bridge/bridge.c": "b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
 f"{STEP_REL}/host-handoff/Program.cs": "5678eac4d7c86c1143459be924a324f8d2030f0fdabedc5d8dddbd6c8a664378",
 f"{STEP_REL}/build/migrationawait.ll": "eb81dae35c034d531daad4de3890122fe31a961708b5d145e68e593aa6c0ad57",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "9ed54f43fd4dddde54ac5ed162b05a3acac258e9f24ea738f7eda46e408ca4eb",
 f"{STEP_REL}/build/migrationawait.o": "cd3e50d0e65895a4bd6acc66aa21eb8bcf292d28b2215b98e22f123a249948f5",
 f"{STEP_REL}/check-report-step56-accepted.md": "56524d12ec0619a5707bcf37f9e27824f53707978b821895bed8683aa70bd0cb",
 f"{STEP_REL}/check-independence-actual-runs-step56.md": "7093a45e90f05c9a26091db81b91fdb396f171e6c3483d067d8660b522325af8",
 f"{STEP_REL}/retrospective-step56.md": "ddacac777b3f0d8ed28481b0a734b4e3c38a66eea398052a79c6757b6f9d257e",
 f"{STEP_REL}/retrospective-step56-ready.md": "ba4d9d47f860018fcebc915b70f633b6587790a43d0a7ee10dbce533d0dd4c76",
 f"{STEP_REL}/check-receipt-step56-ready.md": "4d18ef8251938c9facce4eaa3a15694b5037922d9f0b4a680a0fcdb96a0abba1",
 f"{STEP_REL}/check-packet-step56-pending-attestation.md": "bdf250e3c03b182fd406a7d42c04ead299f69997e6c674cc1bcc2e4ce0e906c3",
 f"{STEP_REL}/logs/verify-step56.log": "4b77fc1e9461007578f708214d4c584c4b641a0eb631aa82cab757b8d9d07494",
 f"{STEP_REL}/logs/compat-step56.log": "c20243ba651a0012c4a166f92f47c9d81403eb7cb1826bdad2e73b241480b840",
 f"{STEP_REL}/logs/task-start-compat-step56.log": "d38714d7956ab38ca9e0903414aa365be2c689d3cca25a71f0b726c60c545f25",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step56.log": "aba0430e7bfbe687d03cb1ffe8dea83f8cd6ed9642289e749c4b66340a3882cd",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step56.log": "662deca62ac62093c4f29f9f656d2de62fdfe0157b5af47cf3e7857ea40f0f71",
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
    for m in ("ретроспектива шага 56 завершена", "`record: completed`", "Outcome (шаг 56): ACCEPTED", "retrospective-step56.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step56-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step56.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step56.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
