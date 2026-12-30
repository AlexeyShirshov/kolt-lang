#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 52 only (after ACT closure write).
Narrow explicit manifest: status + plan-step52-boundary + boundary/freeze
checkpoint logs + accepted step52 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample + probes, experimental compiler + splice/emit
helpers, bridge + fixture + host/inspector sources, generated C# + LLVM IR +
capability + metadata descriptors, canonical outcome.o, reproducible scripts,
check-function/run recipe texts, text logs incl. run logs and inspect logs,
first-failed evidence).
Excluded: shared library liboutcome.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist. Verifies root/HEAD/branch,
ACT-closed markers, accepted hashes, credential scan, staged/committed blob
hashes; commits locally. No candidate edits, no push/fetch/remote/tracking/
publication, no tests, no external refresh. Writes logs/commit-local-step52.log
after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step52"
HEAD_BEFORE = "6cadaabeaa2047fdda4be02d4378d018bb59565a"
MESSAGE = "issue-104-105 Step 52: accepted two-channel ABI outcome slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step52-boundary.md": "0ffdf0ef01c6a4faff21138e5d80516fd3d37dea02169d7855b79305063d7a16",
 f"{STEP_REL}/observation-step52.md": "2e858fa22f17edad4a7bcc46df9c8a92a309871bd2caa8ddddea44b440f7e044",
 f"{STEP_REL}/do-report-step52.md": "2cd30952340becb4962c3afe3b0a327b76c15dc6d50d7fb8dc7834e6d02549c4",
 f"{STEP_REL}/samples/outcomesync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
 f"{STEP_REL}/compiler/kolt_outcome_native.py": "ba7fe5ae152517e82adbd8abb727b95e732ac0d9b65ca15ef126343886caba6d",
 f"{STEP_REL}/fixture/SyncProbe.cs": "013d68e838e89a0450a8feac8a7fa1ee39f8f85ca45370a6c4e56e65d546d8eb",
 f"{STEP_REL}/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
 f"{STEP_REL}/host/Program.cs": "c5999c43ad6a8927a74bad91f7aba4b954d08673890e06ec3237546f18307064",
 f"{STEP_REL}/build/generated/ManagedCaller.cs": "0e204118db74f1fe06bbfaf5b818d5ffe16baf8dd68453a98dcccbb34da9573a",
 f"{STEP_REL}/build/outcome.ll": "4e3e4a643423ef4dbdd177c5d9be546eb739c7cfcfc49f38e965b305741fe8ed",
 f"{STEP_REL}/build/outcome.o": "5450f8956d96058b712230e98e907722ad93ee7949bd16c676f6ab44d86de197",
 f"{STEP_REL}/check-report-step52-accepted.md": "24d8a83f29667c623a24404ff0721aac15274f41a728c3390b142ef1e2baef07",
 f"{STEP_REL}/check-independence-actual-runs-step52.md": "17f678c29fc413d368321cf2a79482e40a7ac7dedf6486e24ffe032ce41f9c68",
 f"{STEP_REL}/retrospective-step52.md": "9ce4fe79529e34510e53a7fcf98479f724f41449e5d4e04c99bae129b97ea993",
 f"{STEP_REL}/retrospective-step52-ready.md": "bce91da40ce6c5806f080b280dcd27061379c20bd063a87f431bd5a526b9aaba",
 f"{STEP_REL}/check-receipt-step52-ready.md": "ce526ee3c5908f434f329ae3c76e6dd3b6181c04f410aae93ac60f020a62774f",
 f"{STEP_REL}/check-packet-step52-pending-attestation.md": "b768a7f6ece9498b9ad3a5357ce7cb9f011ef7abe783351d0f0139085918c930",
 f"{STEP_REL}/logs/verify-step52.log": "a9d231ecce03ff1496a6a70fed080f0b7a0cac9e5f8a021ade3b11c191919a01",
 f"{STEP_REL}/logs/compat-step52.log": "525eaaa88f6df85f98c6a5b2d4dc562458a55618281eb05e53e33bf141f05a24",
 f"{STEP_REL}/logs/task-start-compat-step52.log": "0e49dd42e212f0a7d80803d245bf1d5ff3c8684d072e95f1bae58b98a2c84a5c",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step52.log": "07a913bc0f1bbfc8e35d6ffb6e1297ed06aa3aa9ed651a0804313054041d431a",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step52.log": "a0592e1b1b433a578dd43886149bef02e752e8508ad3be76d0947a1d205e451c",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/outcome.o", "build/outcome.ll", "build/outcome-capability.json",
                "build/metadata-descriptor.json", "build/metadata-descriptor-TAMPERED.json",
                "build/generated/ManagedCaller.cs", "build/generated/OutcomeGenerated.csproj"]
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
    for m in ("ретроспектива готова к сохранению", "record: completed", "Outcome (шаг 52): ACCEPTED", "retrospective-step52.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step52-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step52.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step52.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
