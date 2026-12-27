#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 25 only (after ACT closure write).
Narrow explicit manifest: status + plan-step25-boundary + boundary/freeze/
round1 checkpoint logs + accepted step25 paths (observation, do-report,
isolated compiler, .kolt control samples, canonical generated IR/objects/
hosts, reproducible scripts, all run logs incl. round1 same-path logs and
preserved snapshots, packets/receipts, CHECK r1+accepted reports,
independence, retrospective ready+pinned).
Excluded: temporary host executables (build/native-*, round1 preserved
native-compute), the whole temporary round1/work duplicate area,
__pycache__/core/secrets — reproducible sources/scripts/logs/IR/objects
persist. Canonical .o objects are included deliberately (accepted native
artifacts, as in prior steps); other ELF binaries are rejected.
Prior accepted #104 inputs and the original frozen candidate files are
hash-checked only here (they enter this commit solely as the accepted
step-25 artefacts listed) — no unrelated paths are staged.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, staged/committed blob hashes; stages with git add -f, commits
locally, verifies clean tracked state. No push/fetch/remote/tracking,
no tests, no external refresh, no GitHub changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step25"
HEAD_BEFORE="b013c37a8661c2b0eda5a68e78336282531a1d40"
MESSAGE="issue-104-105 Step 25: accepted executable Kolt-to-native slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step25-boundary.md":"39d95bfc3ae4c41e41c8c06f3e7fde9dfd5092358401f33028453b4074bcd352",
 f"{STEP_REL}/observation-step25.md":"9b0a40c0586ed5d1f9cae090c7a41810b27c04f3c494b63591c75dc4a8ec0a26",
 f"{STEP_REL}/do-report-step25.md":"783b21b9d79a11cec30f7e53ee2b49f6101ebc19b05ea0ff4a92f957aa2cb6ea",
 f"{STEP_REL}/compiler/kolt_native.py":"55ad73d427edc3184211add7496dc5012afb68e660cf7ca1a0c7f4bef74106da",
 f"{STEP_REL}/check-report-step25-r1.md":"f456714d7d6309bf92f533441ecd3ae3c8d8491ba56789f48f89148cbe3d7b51",
 f"{STEP_REL}/check-report-step25-accepted.md":"b783aad6d5094bf2ae0ada514e486010a2545e595cc1d611ea12cbd564ce9e01",
 f"{STEP_REL}/check-independence-actual-runs-step25.md":"ae1cbafe2fa8d9094f55efb4bdb6e9de3eeee58810a343df171fcc9aed6ddc7e",
 f"{STEP_REL}/retrospective-step25.md":"510a373824469189c280fbaaf7294aef9bf72afd6857b180409a3b950f976a8b",
 f"{STEP_REL}/retrospective-step25-ready.md":"104215d4b97c4801d92bf90b808d492ce82b78e29eb675d91cd0d8d4ce618524",
 f"{STEP_REL}/check-receipt-step25-ready.md":"aa1d2ee62d2bab77329d1fb91a9a5019bdd0e2e264ae216f1a752546f998a22f",
 f"{STEP_REL}/check-receipt-step25-recheck-ready.md":"5dcbe17bc8f87d1f5eb5b62570e9837de5649f5f83979a3ee8de58071f874fde",
 f"{STEP_REL}/check-packet-step25-pending-attestation.md":"7f34da4a724645277ad3c924800a5331079180676aaa5fefb957aaa797294832",
 f"{STEP_REL}/step25-body-only-same-path-round1.md":"6c7dfc320f594e14f9447681ca64b55f0ebc50acfec7a5b359b4dd69c13cd604",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step25.log":"fd2198bbd491f35559b74d0423ab2ff57f240df42ed82a05486577d3ba180baa",
 f"{RV1_REL}/logs/external-checkpoint-copy-round1-step25.log":"58dcfd3a57ae2f9cc0fd01c3ee8139841bd000295f2e42af3a2b9453ee2638d5",
}
EXCLUDE_NAMES={"native-compute","native-v1","native-v2","native-v3"}
def git(args,check=True):
    p=subprocess.run(["git"]+args,cwd=WT,capture_output=True)
    if check and p.returncode!=0:
        print(f"git {' '.join(args)} FAILED exit={p.returncode} stderr={p.stderr.decode(errors='ignore').strip()}"); sys.exit(1)
    return p
def gitt(args): return git(args).stdout.decode().strip()
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(rel): return sha_bytes(open(os.path.join(WT,rel),"rb").read())
def main():
    assert gitt(["rev-parse","--show-toplevel"])==WT
    assert gitt(["rev-parse","HEAD"])==HEAD_BEFORE
    assert gitt(["branch","--show-current"])=="experiment/104-105-native-async"
    status_text=open(os.path.join(WT,STATUS_REL),encoding="utf-8").read()
    for m in ("ретроспектива шага 25 завершена","record: `completed`","Outcome (шаг 25): ACCEPTED","retrospective-step25.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step25-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step25.log","external-checkpoint-copy-freeze-step25.log","external-checkpoint-copy-round1-step25.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        # prune temporary duplicate work area and caches entirely
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","work")]
        rel_dir=os.path.relpath(dirpath,WT).replace(os.sep,"/")
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full): excluded.add(rel); continue
            if fn in EXCLUDE_NAMES: excluded.add(rel); continue
            manifest.add(rel)
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_obj=rel.endswith(".o")
        if data[:4]==b"\x7fELF" and not is_obj: print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc")): print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/round1/work/" in rel: print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
        if not is_obj:
            text=data.decode("utf-8",errors="ignore")
            for pat in CRED:
                if pat.search(text): print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    print(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
    for rel in sorted(excluded): print(f"  EXCLUDED {rel}")
    for rel in manifest: print(f"  {rel} sha256={sha_file(rel)}")
    pre=gitt(["diff","--cached","--name-only"]).split()
    if pre: print(f"HOLD: pre-staged paths exist: {pre}"); return 1
    git(["add","-f","--"]+manifest)
    staged=sorted(gitt(["diff","--cached","--name-only"]).split())
    if staged!=manifest:
        print(f"HOLD: staged != manifest\nstaged={staged}\nmanifest={manifest}"); git(["reset","-q"]); return 1
    for rel in manifest:
        blob=git(["show",":"+rel]).stdout
        if sha_bytes(blob)!=sha_file(rel): print(f"HOLD: staged blob != working {rel}"); git(["reset","-q"]); return 1
    print("staged_blobs_verified=all")
    p=subprocess.run(["git","commit","-m",MESSAGE],cwd=WT,capture_output=True,text=True)
    print(f"commit_exit={p.returncode}"); print(p.stdout.strip())
    if p.returncode!=0: print(p.stderr.strip()); return p.returncode
    new_head=gitt(["rev-parse","HEAD"])
    committed=sorted(gitt(["show","--name-only","--format=","HEAD"]).split())
    if committed!=manifest: print(f"HOLD: committed != manifest\ncommitted={committed}"); return 1
    for rel in manifest:
        blob=git(["show",f"HEAD:{rel}"]).stdout
        if sha_bytes(blob)!=sha_file(rel): print(f"HOLD: committed blob != accepted working {rel} sha={sha_bytes(blob)}"); return 1
    print("committed_blobs_verified=all")
    porcelain=git(["status","--porcelain=v1"]).stdout.decode()
    print(f"new_head={new_head}")
    print(f"committed_count={len(committed)}")
    print(f"tracked_porcelain={'CLEAN' if porcelain.strip()=='' else porcelain!r}")
    return 0
if __name__=="__main__": sys.exit(main())
