#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 51 only (after ACT closure write).
Narrow explicit manifest: status + plan-step51-boundary + boundary/freeze
checkpoint logs + accepted step51 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, ready receipt,
pending packet, Kolt sample + probes, experimental compiler, guard +
kernel_trace C support, host/inspector sources, generated C# + LLVM IR +
capability, canonical kernel.o, reproducible scripts, text logs incl. run
logs and inspect logs).
Excluded: shared library liblendbuf.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc and other build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist. Verifies root/HEAD/branch,
ACT-closed markers, accepted hashes, credential scan, staged/committed blob
hashes; commits locally. No candidate edits, no push/fetch/remote/tracking/
publication, no tests, no external refresh. Writes logs/commit-local-step51.log
after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step51"
HEAD_BEFORE = "1429a104f7991fd45bdd5399cbbeab197043659d"
MESSAGE = "issue-104-105 Step 51: accepted reverse acquire-denied ordinary caller slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step51-boundary.md": "4624be470faecf72d90aa84cbec9a47617ccc373ed3a727fff7167535b20a19f",
 f"{STEP_REL}/observation-step51.md": "54f51ea5bf67bc0e13118fbde46c7ebb1db5a3b3569359d30b47e70bd4b768e4",
 f"{STEP_REL}/do-report-step51.md": "ba9e3a5e89cfdc51ae57ac87418db1475fc9c152ee6ee2a66259f96fa47518f3",
 f"{STEP_REL}/samples/lendbuf.kolt": "65d80c0d8bf7fb72e51e64124a0cc620cb05a0cf0d156481cd13e3db4ad551ef",
 f"{STEP_REL}/compiler/kolt_reverse.py": "897bb0c22d816bbb04cbbb22db6746dfd7c1215ecc8043cdb9959ff62cfdfea9",
 f"{STEP_REL}/guard/lendguard.c": "4dda9486b6314c8f069e93ccffd4d92eb6e1a55772f07fc20f4d606384652806",
 f"{STEP_REL}/guard/kernel_trace.c": "13be0fcad4c4b0eb887ca970837f11d161ba5b50a3983b61b8094bd5da66791c",
 f"{STEP_REL}/host/Program.cs": "3bc70681c97682d8ca22a11531beee9d27106661b2c735523ee6c164e4d4a24b",
 f"{STEP_REL}/build/generated/LendGenerated.cs": "d8bbcd1841bd03b121b37a002403512eda635044e32b256065a22ddec299ece5",
 f"{STEP_REL}/build/lendbuf.ll": "07d9e0b40df54d88d08a6695d2b57d27ea0205daf8bc2ce8012f513c3e01fb95",
 f"{STEP_REL}/build/kernel.o": "3aaa2f13993ebb02b3904e5ffc75effab9a6f0225bc2dbc3b38091828a2851e1",
 f"{STEP_REL}/check-report-step51-accepted.md": "d4cd2edc79f1f587d1b7c5bd25513beaaae042ad6d330a402ab9018d43d6e3dc",
 f"{STEP_REL}/check-independence-actual-runs-step51.md": "b756057e4309408f49296cb52c31ca4e088306bd49fd150dec66d1161146e5c3",
 f"{STEP_REL}/retrospective-step51.md": "203df4791a24dfb22c3be5c9c8fc23dbfefce6c51e77c8ec286dbf3e4fa1340a",
 f"{STEP_REL}/retrospective-step51-ready.md": "89dfb153923301f3b8fbd68b4388dc509742d2098bba8b3c35fc51f23da3dfff",
 f"{STEP_REL}/check-receipt-step51-ready.md": "a32f88df35a8b889005a029f1e33c161e5f288aba46fe1f07271c9c4a1ab62fb",
 f"{STEP_REL}/check-packet-step51-pending-attestation.md": "2619606b6f85ed1ffd9393a89c653a1d96e08e20eb6f541f210b892061b6ed82",
 f"{STEP_REL}/logs/verify-step51.log": "64400866adc40e0707c9c7a7d7b964609715b5b3584beb4d05080c6f60744bfe",
 f"{STEP_REL}/logs/compat-step51.log": "7003b959142527cf891f3f64e4610e316824efbdab18f9f0309090b7217f0534",
 f"{STEP_REL}/logs/task-start-compat-step51.log": "805ddbe72211b41bc8877cd6541308f8e2b9b614f6136c25bce7b7bad4930204",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step51.log": "5556b6cc16ca58e59733205982174bddb8b1e5e0e3fc19600d951a70208d8ceb",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step51.log": "182143fa2155a4848662c74afb8bca7dc92a0cacc91cd1855702b40e099ed2ba",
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
    for m in ("ретроспектива готова к сохранению", "record: completed", "Outcome (шаг 51): ACCEPTED", "retrospective-step51.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step51-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step51.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step51.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
