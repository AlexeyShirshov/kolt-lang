#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 58 only (after ACT closure write).
Narrow explicit manifest: status + plan-step58-boundary + boundary/freeze
checkpoint logs + accepted step58 paths (observation/do-report, CHECK
accepted, independence, retrospective ready+pinned, ready + corrective
ready receipts, pending packet, Kolt sample+probes, experimental compiler
with fix, bridge, fixture/host/inspector sources, canonical unifiedfault.o
+ LLVM IR + capability + generated sources + metadata descriptor,
reproducible scripts incl. corrective snapshot/fix/evidence runners,
text logs incl. target/success/missing runs, n1-snapshots, evidence
rounds 1-2, first-pass).
Excluded: shared libraries, executables/caches (build/*-out, obj/bin/out
trees, probe/build intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step58.log after committing."""
import hashlib, os, re, subprocess, sys
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL = ".pdca/status/issue-104-105.md"
RV1_REL = ".pdca/issue-104-105/rv1"
STEP_REL = RV1_REL + "/step58"
HEAD_BEFORE = "6fe6470f5170045f29fd5507e88dc31d06967f9d"
MESSAGE = "issue-104-105 Step 58: accepted unified containment slice (ACT closed)"
CRED = [re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED = {
 f"{RV1_REL}/plan-step58-boundary.md": "3e65ddd4eb54d0fa6bd20fb4cff1a9f4b0811b44e8e124e2f4f02be0d23ee281",
 f"{STEP_REL}/observation-step58.md": "9e2669b196944a46a1186681b4287bb4bc31bb0ae28af4a66a79b9416780c4d2",
 f"{STEP_REL}/do-report-step58.md": "7cbc4304ac1b6382c6d13f15dd8157cc45334ba2b28255f7152c7d06cf063f1a",
 f"{STEP_REL}/samples/unifiedfaultsync.kolt": "8acf1741302d5d9438e9c0230d58942cb4634ee97dea977fecc42e697dea7d21",
 f"{STEP_REL}/compiler/kolt_unifiedfault_native.py": "8ba7647d38e6e06c5aaccc333c2a50d6f34adfafc236c7e23cf05c9b641425c4",
 f"{STEP_REL}/bridge/bridge.c": "cbba04a6dfd2461533017bce4749379c2cfe9d6bef0ceca00f4f2ca85a05b3d2",
 f"{STEP_REL}/fixture/SyncProbe.cs": "2ecd1502193e800887d35c56bb780774415034b1acdb67e4fe2ec07919139f7b",
 f"{STEP_REL}/host/Program.cs": "17fe19eff825543a2a356a757596ac5a77b7462853c2475f8ace45acaf20ca2c",
 f"{STEP_REL}/inspector/Program.cs": "9c072f64e8afaf60d7a2b4ed6cd6cd17cfada7ff631039a154dc7fb18cf053f1",
 f"{STEP_REL}/build/unifiedfault.ll": "65cf36689b6c398bc2a1f625d5befcc95133b159bb4d2414c616cf58912bfcb4",
 f"{STEP_REL}/build/unifiedfault.o": "a8a22bc8fa959315786b57bb81ddf81ee05aa803efe59ffe1b11904387301ba4",
 f"{STEP_REL}/build/unifiedfault-capability.json": "385cd877ce12bc42ead566d9ac5edb8bfa76fc25f5274a917a99746730b70d0a",
 f"{STEP_REL}/build/generated/ManagedCaller.cs": "e010b64ede8296ab808ce8d11cdcdbce9b7636d2949ec8acf8b69d8a2ced864b",
 f"{STEP_REL}/build/generated/UnifiedFaultGenerated.csproj": "ff89b435e330d8705a5fb666b9552caaaa81a614ebf946743d9273d47aafd963",
 f"{STEP_REL}/build/metadata-descriptor.json": "9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574",
 f"{STEP_REL}/check-report-step58-accepted.md": "fb2bcc19cd193a257d8346dee1c7abc8ab223e2e11453dc1234221ec3d8a5f11",
 f"{STEP_REL}/check-independence-actual-runs-step58.md": "aa9b30d18292eebf5e5b1f3cdf6305281360fad56d41e42b73f521f912e5cad6",
 f"{STEP_REL}/retrospective-step58.md": "fff0e281c9d05ed47b4cca034fc0d0bbaac436b844487f2265d4907e3f7e3001",
 f"{STEP_REL}/retrospective-step58-ready.md": "7e160b8efe646beb136b9c5939cc2c593e82e32b78e7e7d6646e272f4ec2cc47",
 f"{STEP_REL}/check-receipt-step58-ready.md": "b38915eb3b07568d10705ab035dc2e4fb68163c7aebed2c9d36ba4cdcf97e169",
 f"{STEP_REL}/check-receipt-step58-recheck-ready.md": "7346ebd28de42ae76bafaf252f4895eb3b2d385aa90e3b3104eefe2b679dd8a8",
 f"{STEP_REL}/check-receipt-step58-corrective-recheck-ready.md": "09ede571d232b5a890345076e52fcc87e50f0f4fdab614e7575f280cf2eab4f3",
 f"{STEP_REL}/check-packet-step58-pending-attestation.md": "9532f922d62fe8be43d9c5130e6e0e0123de75c9b24d24497913a984c383c419",
 f"{STEP_REL}/logs/verify-step58.log": "7d8f9dd0e4ce0098bcbf564e1526a88b84657a4c96c02a474333e8fac77990c1",
 f"{STEP_REL}/logs/compat-step58.log": "65aa6c8f995db25a4d2598e5d3212cff7a5cc88b6f89e8316d80137ab07a1be7",
 f"{STEP_REL}/logs/task-start-compat-step58.log": "96bd4113ea684a7ec0ef761083225fa61a9003b1d01aab592f78e30335c93443",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step58.log": "1130a40bbd325273f572409a6cbd07d6cac91389b0e2a8062732e46b6d57c616",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step58.log": "5273f2e3fa73e8a466d412b606f19b5e85a57e0c74235960417bd75bc51f6920",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze58-n2.log": "5b2a9ee54b85f3e4e36f7f1b1870128334c9692a55c19e25f060ae37c650b16f",
}
EXCLUDE_EXT = (".dll", ".pdb", ".exe", ".so", ".a", ".dylib", ".pyc", ".bc", ".bin", ".nettrace")
BUILD_EXTRAS = ["build/unifiedfault.o", "build/unifiedfault.ll", "build/unifiedfault-capability.json",
                "build/generated/ManagedCaller.cs", "build/generated/UnifiedFaultGenerated.csproj",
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
    for m in ("ретроспектива готова к сохранению", "`record: completed`", "Outcome (шаг 58): ACCEPTED", "retrospective-step58.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel, want in EXPECTED.items():
        if sha_file(rel) != want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest = {STATUS_REL, f"{RV1_REL}/plan-step58-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step58.log"}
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
    logpath = os.path.join(WT, STEP_REL, "logs/commit-local-step58.log")
    open(logpath, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
