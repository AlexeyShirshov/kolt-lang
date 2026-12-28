#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 46 only (after ACT closure write).
Narrow explicit manifest: status + plan-step46-boundary + boundary/freeze
checkpoint logs + accepted step46 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, Kolt sample +
probes, experimental compiler, guard C support, host/inspector sources,
generated C# + LLVM IR + capability, canonical build/kernel.o,
reproducible scripts, text logs incl. run logs and preserved first-failed
logs, pending packet + ready receipt). Excluded: shared library
liblendbuf.so, executables/caches (build/*-out, obj/bin/out trees,
*.opt.bc, lendguard.o and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step46.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step46"
HEAD_BEFORE = "3d3bd3a5c9374cef69a9064e598bd59b0e039f22"
MESSAGE = "issue-104-105 Step 46: accepted scoped lend slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step46-boundary.md": "a7edc569b1622f7bda983755261225102d6baf18ba8e008e83f562434b02bbbf",
 f"{STEP_REL}/observation-step46.md": "6da8acbb2974c324a808aa0d56ae7b10bdc7130c1036ba9e0af10cbcc7134576",
 f"{STEP_REL}/do-report-step46.md": "bf8ff4d8317a826669353dfc9569747fabb64b44b3bd1ff8f2380cb90d9360dc",
 f"{STEP_REL}/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
 f"{STEP_REL}/compiler/kolt_lend.py": "e1da337cc0b2814e187a1a6d59460a77de8c534109ebb1237c8900ff02171a77",
 f"{STEP_REL}/guard/lendguard.c": "4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806",
 f"{STEP_REL}/host/Program.cs": "d2b7d6aa8374218e9145de0ef90efce480ffd6f285a74034cd96e3ec3e300231",
 f"{STEP_REL}/build/generated/LendGenerated.cs": "6d02a5a6a3c4b12d254ec3bacec7d9fec9d91649a7bb82ea1a3533076ef11b1c",
 f"{STEP_REL}/build/lendbuf.ll": "198fe60868d9e2e5f968be81aadf7fdd606840bb2f386828034fa26e72601295",
 f"{STEP_REL}/build/kernel.o": "d2396c3b4d514bdff649eff41fdd3bee4bb01ac84cb7282ce8cafd995cf48999",
 f"{STEP_REL}/check-report-step46-accepted.md": "6119ed69139929decfb5a6fe4c1d981c87ddb0673b8fd5f3bb2decfdf7eefc65",
 f"{STEP_REL}/check-independence-actual-runs-step46.md": "ffd599b74d752ff39fba1ca9efbfab9050afafe92e768abcf3d94f47d9e6e2d3",
 f"{STEP_REL}/retrospective-step46.md": "54812195eddfc225a0dfb4a441895b022551b6d5f2e9268cf24ae3c5ddde4ca3",
 f"{STEP_REL}/retrospective-step46-ready.md": "af2471f1a6d2239a05cdef78016e14db213e5a2171396741413455460d68db4d",
 f"{STEP_REL}/check-receipt-step46-ready.md": "38e2f28f512a4e3366946f17d6187cb09329cca51e1881c7e42b8f5c849b464c",
 f"{STEP_REL}/check-packet-step46-pending-attestation.md": "9f8fce8f89e37b0c01cb4671874b7ced69615ef150974bfb469cedcdd35850b7",
 f"{STEP_REL}/logs/verify-step46.log": "a6506ef84496d8bf2c75a190dcdf40c39aa659987bb00dfee3cbf18ac038f4b8",
 f"{STEP_REL}/logs/compat-step46.log": "9902a7137842ae9ac390867fad99014e26391ddb89f0238891ca441cea2ce280",
 f"{STEP_REL}/logs/task-start-compat-step46.log": "f169b6f61836f41e5130d1855ab5b0eaab1864d06125f1f0eb044da79ad555ee",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step46.log": "bc88fca9593e3ed69eb8e7ec19d041d80ad925c6826d99fd4f5fc097790922f4",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step46.log": "4bebdc46ab5410966d356e3a04e482d189ef3982977cbc90f8711f8726dc6c08",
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
    for m in ("ретроспектива шага 46 завершена", "record: completed", "Outcome (шаг 46): ACCEPTED", "retrospective-step46.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step46-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step46.log"}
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
    # Durable post-commit summary (this log file itself is not in the commit).
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step46.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
