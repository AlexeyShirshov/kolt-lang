#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 24 only (after ACT closure write).
Narrow explicit manifest: status + plan-step24-boundary + boundary/freeze
checkpoint logs + accepted step24 paths (observation, do-report, .kolt
samples, fixture/inspector sources, scripts, logs/metadata evidence,
packets/receipts, CHECK report, independence, retrospective ready+pinned).
Excluded: transient compiled .NET binaries (.dll/.pdb/.exe) and bin/obj/out
cache, __pycache__/core/secrets — reproducible sources/scripts/logs persist.
Prior accepted #104 inputs hash-checked only (not re-added here).
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, ELF rejection; stages with git add -f, verifies staged blobs ==
working files, commits locally, verifies committed blobs == accepted
working hashes and clean tracked state. No push/fetch/remote/tracking
changes, no tests, no external refresh, no GitHub status changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step24"
HEAD_BEFORE="65a4c180e8251d6e7321ae925b1e27329a9c28de"
MESSAGE="issue-104-105 Step 24: accepted #105 diagnostic boundary (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step24-boundary.md":"d2c0bf2f7daee840bf91f91dc8b5502236a0e617d5e289e7167a34868e99d0b0",
 f"{STEP_REL}/observation-step24.md":"e5aea46c671fb2995b6b1f978474d2aa90313f682ca5cde6b551c8ca466d7b9e",
 f"{STEP_REL}/do-report-step24.md":"6f1d41d6928ff90ee60f3bf562b80262be6a25d09d3d44400a1a129355c5ffc4",
 f"{STEP_REL}/check-report-step24-accepted.md":"7cab66bdd1bbe1d6045ea4eaef0a9749f5c54f395775b43f5c35d727af73564d",
 f"{STEP_REL}/check-independence-actual-runs-step24.md":"e8df78e14dd8f68de209ed931a18b7ef8bd8454985aefdb19c5c0422b8bd394d",
 f"{STEP_REL}/retrospective-step24.md":"3d93aca444eba45fbcb2c61bc94713101848edc7595465b18bfdf2c44a7d3332",
 f"{STEP_REL}/retrospective-step24-ready.md":"ce2b8689237deaacdbb4b0351471bb18b234e30594d7bbe01dd5ba49ad4c8b60",
 f"{STEP_REL}/check-receipt-step24-ready.md":"6897ee11ef6e355d7d2562ec2db64eca2eca3e915dcad37c4c7ecf0e1835fe06",
 f"{STEP_REL}/check-packet-step24-pending-attestation.md":"7fe4a9a84730771472c8c853983dea9989e2a39547d9c378a4c6890b8a85fcb6",
 f"{STEP_REL}/fixture/Reader.cs":"13e293375e6be2e067b5a7a9578ef8b330af5fc28031a7fbb826b301ab5e63a0",
 f"{STEP_REL}/samples/a-obtain-task.kolt":"70a5a511b1178975f0f9579696df1f03567d2ddf796ed33e13b8b301236ce290",
 f"{STEP_REL}/logs/verify-step24.log":"96cab8e0f6e1e29e0de948468ac5c0cbab6c727d3adcdd6d70e85ee9c6a339ad",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step24.log":"3b667f3016a2344d6400a1a7319023d631d575e4af058724ba9dd0b65cf4973c",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step24.log":"be620feb6ba921f2a7c168ead2d7109047d9997b0db273db16994ef1c95d9d21",
}
EXCLUDE_EXT=(".dll",".pdb",".exe",".so",".a",".o",".dylib",".pyc")
EXCLUDE_DIRS=("__pycache__","bin","obj","out")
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 24): ACCEPTED","retrospective-step24.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step24-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step24.log","external-checkpoint-copy-freeze-step24.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            parts=set(rel.split("/"))
            if parts & set(EXCLUDE_DIRS): excluded.add(rel); continue
            if fn.startswith("core") or fn.endswith(".core"): excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full): excluded.add(rel); continue
            if fn.lower().endswith(EXCLUDE_EXT): excluded.add(rel); continue
            manifest.add(rel)
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        if data[:4]==b"\x7fELF": print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.lower().endswith(EXCLUDE_EXT): print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/bin/" in rel or "/obj/" in rel or "/out/" in rel: print(f"HOLD: cache/bin path in manifest: {rel}"); return 1
        text=data.decode("utf-8",errors="ignore")
        for pat in CRED:
            if pat.search(text): print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    print(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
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
