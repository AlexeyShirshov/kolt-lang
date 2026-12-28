#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 48 only (after ACT closure write).
Narrow explicit manifest: status + plan-step48-boundary + boundary/freeze
checkpoint logs + accepted step48 paths (observation/do-report/eligibility
rule final, CHECK accepted, independence, retrospective ready+pinned,
Kolt samples incl. probes + rejected variant, experimental compiler,
bridge C support, fixture/host/inspector sources, per-mode generated C# +
LLVM IR + capability/descriptor, canonical per-mode eligibility.o,
reproducible scripts, text logs incl. run logs and preserved first-failed
logs, pending packet + ready receipt). Excluded: shared libraries
libeligibility.so, executables/caches (build/*-out, obj/bin/out trees,
*.bc intermediates, bridge.o and other build intermediates),
__pycache__/core — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step48.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step48"
HEAD_BEFORE = "0a037f52365105c1b3b04a0af43b33bde6cb8e41"
MESSAGE = "issue-104-105 Step 48: accepted eligibility rule 105-S4 slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step48-boundary.md": "1069370a268b68ca66eb5457b3cf989bafb460b0d876103981852ff5e960790e",
 f"{STEP_REL}/observation-step48.md": "993d80d4c3937b7b280854fd0431f40abde162c215552756404d070f0b7b0108",
 f"{STEP_REL}/do-report-step48.md": "5fee837df06f19be4722e3e7ee45bd856b5bda3178bba39980ef9a56c5be65b4",
 f"{STEP_REL}/eligibility-rule-105-S4.md": "8471af60b1ea59db6e444afebafe71497a475717460e227d1be6f06277906c53",
 f"{STEP_REL}/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
 f"{STEP_REL}/compiler/kolt_eligibility_native.py": "a9b6121732c28c79f575b5f699a97f959f4a93d185a53d312dc68d7f60f6bed6",
 f"{STEP_REL}/bridge/bridge.c": "3ee9d3cd40829cf779f54ab7ebeae55d4e497d594d9c2d2aed5e96c6d6cd14f9",
 f"{STEP_REL}/fixture/SyncProbe.cs": "58c9050dd95b224016fa4dbeaa602ceb44c0d7b8e765f76f49036303d659a6a6",
 f"{STEP_REL}/host/Program.cs": "6be81565e7703853fb1f43a8177ebedca90ba62f1bddd5c81909113c39e2b7b6",
 f"{STEP_REL}/build/original-snapshot/ManagedCaller.cs": "daf910f79afb75169ac6e2c093b0445a059816b71924225066c30e506a698c48",
 f"{STEP_REL}/build/variant-snapshot/ManagedCaller.cs": "20b46028943a10cd53cfac14e4e743b40345f361871760a41a0d5be3cb22e6d4",
 f"{STEP_REL}/build/original-snapshot/eligibility.ll": "1e90c10f174cd84bf75122d17c4c1fa3757fdfe92538824403e35027a425eea9",
 f"{STEP_REL}/build/variant-snapshot/eligibility.ll": "12544dfee3e8517f10eafe976be224257d4a85dabcd3dd58f7249085c3c94f2a",
 f"{STEP_REL}/build/original-snapshot/eligibility.o": "798d46536bf15096e10cc2214e762d305fceccb5fd5ad5efdd798d853fcad27a",
 f"{STEP_REL}/build/variant-snapshot/eligibility.o": "6e27ceed6d33d36d0a8c8b5ff5d2cb83ef8fe3fdd5dc2d30d2595804756b5b07",
 f"{STEP_REL}/check-report-step48-accepted.md": "9ef4c07d2d4fc84b39d901ffa28d59506a30aaee8898539e3685c9b9466e96ee",
 f"{STEP_REL}/check-independence-actual-runs-step48.md": "a7263d042f4316ef9046e21ebda6ace3c4f68193823e23c3dc378415719146d7",
 f"{STEP_REL}/retrospective-step48.md": "7366e2b5f560b33c56f74176a93ba68888dd72636dc622b85bc30e7c6b0a561e",
 f"{STEP_REL}/retrospective-step48-ready.md": "25fec45ef5e0b49291437c3f0a80b8db78d037f1aa92d436350df79ec54aed7d",
 f"{STEP_REL}/check-receipt-step48-ready.md": "785f943b649d8628c47a3579d5caff1ad7254ca67c0b687e34874a9a82db23b0",
 f"{STEP_REL}/check-packet-step48-pending-attestation.md": "4b36f565955a5a9b7d6ed24d30aefdb82d0bff820ecb029dfa1b5cae2c8081fd",
 f"{STEP_REL}/logs/verify-step48.log": "f97a852760a35f4199162dcdebadd98f72d79194e7eb8503f5cf996285b10830",
 f"{STEP_REL}/logs/compat-step48.log": "ecd5db52b906cbe3f581df215b5064df343b2f1f84dbfe1c0a4c15ec198a14f7",
 f"{STEP_REL}/logs/task-start-compat-step48.log": "5df0b634df19db6b30c868adc5723481bdddf893a9bf27108a653e77a615ebd2",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step48.log": "5a95f47c8ce6e468fc5579ac213c3fd44875582f3a2d210d342d11148d3ad0e9",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step48.log": "be9893f4d4bd11d00ef3e3ae0de1be01628e0b6cfa576c3fb6d7fb088a22ca75",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = []
for _m in ("original", "variant"):
    BUILD_EXTRAS += [f"build/{_m}-snapshot/eligibility.o", f"build/{_m}-snapshot/eligibility.ll",
                     f"build/{_m}-snapshot/eligibility-capability.json",
                     f"build/{_m}-snapshot/ManagedCaller.cs", f"build/{_m}-snapshot/EligibilityGenerated.csproj"]
BUILD_EXTRAS += ["build/metadata-descriptor.json"]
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
    for m in ("retrospective: complete", "record: completed", "Outcome (шаг 48): ACCEPTED", "retrospective-step48.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step48-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step48.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step48.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
