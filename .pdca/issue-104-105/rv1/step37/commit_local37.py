#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 37 only (after ACT closure write).
Narrow explicit manifest: status + plan-step37-boundary + boundary/freeze/
round1 checkpoint logs + accepted step37 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/fixture-race/fixture-multi/host/
host-completed/host-fault/host-cancel/host-race/host-multi/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipts, preserved dev-failure
logs and sensitivity snapshots, packets/receipts, CHECK r1, scout,
evidence round1, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libmultiawait.so, preserved sensitivity libs), dotnet build
caches (obj/bin/out trees, build/host-*-out|fixture-*-out|inspector-out),
the temporary sensitivity/work duplicate area, __pycache__/core/secrets —
reproducible sources/scripts/logs/IR/objects persist. Canonical .o
objects are included deliberately (accepted native artifacts, as in
prior steps); other ELF binaries are rejected.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, staged/committed blob hashes; stages with git add -f, commits
locally, verifies clean tracked state. No push/fetch/remote/tracking,
no tests, no external refresh, no GitHub changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step37"
HEAD_BEFORE="5a43431cae97dc75780af9811b8f491644aee68b"
MESSAGE="issue-104-105 Step 37: accepted concurrent completions (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step37-boundary.md":"de345bcbd3bae7eab3722917d614eb71815fcdc29bdcf7a183d70271a2ce75b2",
 f"{STEP_REL}/observation-step37.md":"eee86eea580b9b5dd3b9982bede0d541026dacc489d59636492f4c38ee1a7b40",
 f"{STEP_REL}/do-report-step37.md":"94c906b8a7df5c13c5a2822780d766a3750d9be72ede2d7001e19fe5247b8b67",
 f"{STEP_REL}/compiler/kolt_multi_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/fixture-multi/Reader.cs":"1d890039ba700e380a27a20cc18d24a61361aa9114a1168b2ee151534d095841",
 f"{STEP_REL}/check-report-step37-accepted.md":"44b87f713d52ac538bd75cc4bcfa0ea40ad16819d3303478ef9bd4b6c768cf78",
 f"{STEP_REL}/check-independence-actual-runs-step37.md":"b7c7d8be5018a3c4f9355f43ceddb18946d741cbed39d9740291695508f3e021",
 f"{STEP_REL}/retrospective-step37.md":"26bf9706fe37c0c518566195aa49f658f1cba4dfbc9c312390a74b580b0a0e17",
 f"{STEP_REL}/retrospective-step37-ready.md":"1b7fc66884a4c516c0f677b80dab0653c09865773394d2931f19feccc37ef666",
 f"{STEP_REL}/check-receipt-step37-ready.md":"51367e4335263140ae865dc8d6cc7e7c7fe869a0873a3a05dc9fc1245702a55c",
 f"{STEP_REL}/check-packet-step37-pending-attestation.md":"403e08a20b3dd20f319b2ae1ff52e486f6d3eaeda103b90e1169e0f07f79ed39",
 f"{STEP_REL}/logs/verify-step37.log":"85f86e3b176e47616823720f1df8dfaaf4604dd06a4c4089ff57c1efd35e6b88",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step37.log":"35916f44136c151cbb540a08c2219fdf3d5ce1b836db4c7da65d45f9423ca59b",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step37.log":"1a8267af03358873011831fe317c00a99be3a2d8c46e8cd7eb285253b0cfb7a6",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libmultiawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out","host-fault-out","fixture-fault-out","host-cancel-out","fixture-cancel-out","host-race-out","fixture-race-out","host-multi-out","fixture-multi-out"}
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
    for m in ("ретроспектива шага 37 завершена","record: `completed`","Outcome (шаг 37): ACCEPTED","retrospective-step37.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step37-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step37.log",):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in PRUNE_DIRS]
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
        if "__pycache__" in rel or "/sensitivity/work/" in rel or "/obj/" in rel: print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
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
