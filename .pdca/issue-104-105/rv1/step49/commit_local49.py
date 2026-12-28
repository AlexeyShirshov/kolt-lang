#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 49 only (after ACT closure write).
Narrow explicit manifest: status + plan-step49-boundary + boundary/freeze
checkpoint logs + accepted step49 paths (observation/do-report/eligibility
rule final, CHECK accepted, independence, retrospective ready+pinned,
Kolt sample + probes incl. rejected variant, experimental compiler,
bridge C support, fixture/host/inspector sources, generated C# + LLVM IR
+ capability/descriptor, canonical missing.o, reproducible scripts,
text logs incl. run logs and inspect logs, pending packet + ready receipt).
Excluded: shared libraries libmissing.so, executables/caches (build/*-out,
obj/bin/out trees, *.bc intermediates, bridge.o and other build
intermediates), __pycache__/core — reproducible sources/scripts/text
logs persist. Verifies root/HEAD/branch, ACT-closed markers, accepted
hashes, credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step49.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step49"
HEAD_BEFORE = "a872a144efc970e46057519eae1281200d7161d7"
MESSAGE = "issue-104-105 Step 49: accepted missing-callback refusal slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step49-boundary.md": "add6d578f920342d7ce85b0695e73bdb3dd0b77d25eb1efe61fddb96485ef6f4",
 f"{STEP_REL}/observation-step49.md": "8307b4672ef51a6374892494876f303a507cb81e9d9b79226f2b6504b93f40ed",
 f"{STEP_REL}/do-report-step49.md": "f6188fa3fc4b0d42840606a477a85b9c496d30aadfa7f541e544c625bae53420",
 f"{STEP_REL}/eligibility-rule-105-S4.md": "6e9e92621352eddfedff3fda12e0e59059ff202f0c7e02c0e8c8ed2654c68e7f",
 f"{STEP_REL}/samples/mixedsync.kolt": "cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
 f"{STEP_REL}/compiler/kolt_missing_native.py": "ea2200b40226e253bbd19dd0943bb4010813e00057c50631782184075683f66a",
 f"{STEP_REL}/bridge/bridge.c": "196dcb8ee0ab489503dafc23bd53dfe0d7f2562795aa20901fe3ffe6961dc796",
 f"{STEP_REL}/fixture/SyncProbe.cs": "ab30b31362c1a6f00715bcd4697e9eaf50898cf2a1a50a2692d773bcb7368416",
 f"{STEP_REL}/host/Program.cs": "a7e944ed021575b79e681bfccb0d3a49b4c39ef6fd65ddbf4b5b2f7a309f678d",
 f"{STEP_REL}/build/generated/ManagedCaller.cs": "c3e1374a01baecaa5058420b64d8c11f3b30936018ae02057c9ae6e7f2a9cda8",
 f"{STEP_REL}/build/missing.ll": "b1924f40c00a8aa612dce79fa1c4b0a0db85de8c65880f6654e4b78ef266a2e7",
 f"{STEP_REL}/build/missing.o": "c9f6e1a1bb2e30860071d518d5decd1259239db1005ebd7343f5f5e680d6d8d1",
 f"{STEP_REL}/check-report-step49-accepted.md": "d5a0a7e24269bffcf3260566af5c57636b80de1ea0e66623254817fd777d2984",
 f"{STEP_REL}/check-independence-actual-runs-step49.md": "9c51a2e63d7024063d4004d5dfc0ec89e82bce025509423164445671fdfd91b8",
 f"{STEP_REL}/retrospective-step49.md": "d238f83fb97d3eedcdaed939bd8d83c6bd9b4de862ce8a5c29b4dd29632dca37",
 f"{STEP_REL}/retrospective-step49-ready.md": "aba716862591995af3c70c8ebec7aa6a416995a64d2a654801fd9cac51ae83dd",
 f"{STEP_REL}/check-receipt-step49-ready.md": "0dd058dee95652c34b39887791ec4900b904e277fed703f1e57b980d2250b7c1",
 f"{STEP_REL}/check-packet-step49-pending-attestation.md": "b71d8485b276ab57863c91c05c23180cd8a494522f0f549446b46c57de12e5fc",
 f"{STEP_REL}/logs/verify-step49.log": "3456be8b134bf136428a386c764ccfc6919ba2985f574b6eb275b150b35267d1",
 f"{STEP_REL}/logs/compat-step49.log": "93481b915a09ac7f43ab2807637e2597a2034084d0f36324fceaa617ad6157b9",
 f"{STEP_REL}/logs/task-start-compat-step49.log": "f4d24e7c413cdd12eeb4f2b1957fe6388b464138db514c827bf4f9dad08f7d08",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step49.log": "db35b657c510fb06c630c0b1894c311ca695de4eff26abc5b6aeafd606573afc",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step49.log": "1e86819116e5662c87a76aca41f5ca7c60d47afe97873695626adf3dd7bdd140",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/missing.o", "build/missing.ll", "build/missing-capability.json",
                "build/generated/ManagedCaller.cs", "build/generated/MissingGenerated.csproj",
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
    for m in ("ретроспектива шага 49 завершена", "record: completed", "Outcome (шаг 49): ACCEPTED", "retrospective-step49.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step49-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step49.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step49.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
