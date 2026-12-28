#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 57 only (after ACT closure write).
Narrow explicit manifest: status + plan-step57-boundary + boundary/freeze
checkpoint logs + accepted step57 paths (observation/do-report, CHECK
accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample+probes, experimental compiler, bridge,
fixture/host/inspector sources, canonical otherfault.o + LLVM IR +
capability + generated sources + metadata descriptor, reproducible
scripts, text logs incl. target/success/missing runs and first-pass).
Excluded: shared library, executables/caches (build/*-out, obj/bin/out
trees, probe/build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step57.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step57"
HEAD_BEFORE = "19d408acc6d628d0db354660b4fe0c69cb4f0bb3"
MESSAGE = "issue-104-105 Step 57: accepted other-exception containment slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step57-boundary.md": "b1e3d33bfe5a8a57a6fe60469799d9d2a34ab7a06c17bb3aa9981766b95daddf",
 f"{STEP_REL}/observation-step57.md": "e761db691e00d55515c8d165bb5b03d3eaf9c7f377c019918c72a3218d83f60f",
 f"{STEP_REL}/do-report-step57.md": "78b76d6bd9fd8b5941b935e2b50279e3c7cfeaf72ff6ad61416617c58c406a12",
 f"{STEP_REL}/samples/otherfaultsync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
 f"{STEP_REL}/compiler/kolt_otherfault_native.py": "c3705060ab8f1d18b5019f8555b229abe8527cd2449b9d169633709bb3510ce2",
 f"{STEP_REL}/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
 f"{STEP_REL}/fixture/SyncProbe.cs": "b324fca2c84beddf2da6610c0afdfcacff0e5013945b1c8199a86fd00c4224bb",
 f"{STEP_REL}/host/Program.cs": "6e21f10fc551115f12ab41835fda5629b1c0f1e0b8514570319279a15f937fe6",
 f"{STEP_REL}/inspector/Program.cs": "fa0ea279175c95245788c4d7dc84e0105ec641f0d7d82ece36aa7963ab529340",
 f"{STEP_REL}/build/otherfault.ll": "957e7f39e536108490fb42741465d8916c0c5ba7b72bf172b98fe9840728a842",
 f"{STEP_REL}/build/otherfault.o": "5bbe69bcce3f8a45f14fa09a17bd380cbc405c735272580956ecefb71c8f1539",
 f"{STEP_REL}/build/otherfault-capability.json": "5eadee974f711192e394cd2c98ae6f0db329b3435641062fa7aa3e39b982e05d",
 f"{STEP_REL}/build/generated/ManagedCaller.cs": "c531c7863044bfad2757f5e07c1766efc4130732fae5f625dabf4b683c3c7e94",
 f"{STEP_REL}/build/generated/OtherFaultGenerated.csproj": "8d3768b344b07fdc05df2a4d740066e62d0ffecd93fcbf832f5016818c8e845b",
 f"{STEP_REL}/build/metadata-descriptor.json": "9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574",
 f"{STEP_REL}/check-report-step57-accepted.md": "fc71e8f728762bf590ac2eae93e1c73da97757ba10f4aad1402f746cdd895040",
 f"{STEP_REL}/check-independence-actual-runs-step57.md": "f05762d9ec8910a628a15a71a58223fb6b39af53c250c31386e02b63cab222a8",
 f"{STEP_REL}/retrospective-step57.md": "d7203d3c3fd0d3c6b5f9ac7c6d2eaebd1f6943a29f7153b8ab5b22a46d96e8bc",
 f"{STEP_REL}/retrospective-step57-ready.md": "58c777cd9a5d5b37c9dbd2e71113c794d2f6cbd9392be85c1247ca7af8718789",
 f"{STEP_REL}/check-receipt-step57-ready.md": "fc599e30360911f5ac9836359c1919add24e5b7ad69709e25643f2b7cc0107c7",
 f"{STEP_REL}/check-packet-step57-pending-attestation.md": "4d6ba175613f4f828a5b0ce0328ccb4f84262a9e60ca450c9114da79db1422a7",
 f"{STEP_REL}/logs/verify-step57.log": "50f5393934524cc81454d1db91d33af7718785a96fcc115d4c609ef25f2956c6",
 f"{STEP_REL}/logs/compat-step57.log": "59c7a41ee34e4cbff26fa67ded33f2093035d700cc2b3144afa8e2d867a7621e",
 f"{STEP_REL}/logs/task-start-compat-step57.log": "972c884b250a2bceccae9034581bee127e9c8321366c2072699d32023213f053",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step57.log": "cbd1b69e022ec873856bc86ae8113612dbdd42dc1f7ecfad18f0f034c4533a28",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step57.log": "57c134ba4283e90c58cd7e29e9f94e6598b457d31d6140e4ac701c2abb1add17",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/otherfault.o", "build/otherfault.ll", "build/otherfault-capability.json",
                "build/generated/ManagedCaller.cs", "build/generated/OtherFaultGenerated.csproj",
                "build/metadata-descriptor.json"]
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
    for m in ("ретроспектива шага 57 завершена", "`record: completed`", "Outcome (шаг 57): ACCEPTED", "retrospective-step57.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step57-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step57.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step57.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
