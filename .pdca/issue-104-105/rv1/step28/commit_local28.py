#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 28 only (after ACT closure write).
Narrow explicit manifest: status + plan-step27-boundary + boundary/freeze
checkpoint logs + accepted step27 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/host/host-completed/host-pending/inspector sources,
canonical generated IR/objects/hosts/descriptor/capability,
reproducible scripts, all run logs and preserved sensitivity snapshots,
packets/receipts, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libpendingawait.so, preserved libpendingawait.so; standalone red-old apphost copy), dotnet build caches
(obj/bin/out trees, build/host-*-out|fixture-*-out|inspector-out), the
temporary sensitivity/work duplicate area, __pycache__/core/secrets —
reproducible sources/scripts/logs/IR/objects persist. Canonical .o
objects are included deliberately (accepted native artifacts, as in
prior steps); other ELF binaries are rejected.
Prior accepted #104/#105 inputs are included solely as the accepted
step-27 artefacts listed — no unrelated paths are staged.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, staged/committed blob hashes; stages with git add -f, commits
locally, verifies clean tracked state. No push/fetch/remote/tracking,
no tests, no external refresh, no GitHub changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step28"
HEAD_BEFORE="69ac3dd47789e5d2e92dfcd783ee03547cb8465c"
MESSAGE="issue-104-105 Step 28: accepted pending await with loop dispatch (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step28-boundary.md":"15e16afd20b5737fa9c71a73e0fbca6a19919af92c60c192da2a6eda5a7c546a",
 f"{STEP_REL}/observation-step28.md":"83f59fc41ca4599ad962bd4152f1f9924c002675d68b1baee86720e37f9180b6",
 f"{STEP_REL}/do-report-step28.md":"40fd4060b4c10dd421762c77c03ff97a5f46b6c29c44e7710ddf4a616c764a80",
 f"{STEP_REL}/compiler/kolt_pending_native.py":"eec333fcf239a250906c2f16b07d4668e9d403669426ed55871b04b45e7f3387",
 f"{STEP_REL}/bridge/bridge.c":"a15d862a461c13bf70b4fd12b9d03e83c3f2e94faa790b44a711f5d5c3027385",
 f"{STEP_REL}/host/Program.cs":"ee5a54e12394a39807c89b9031fe3da953cb53162e8d06134e8ac7104399d118",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/check-report-step28-accepted.md":"7c6add7453ccdfe978d0a342f273618fd4edbcdcf425d87eae8940f1f9a23043",
 f"{STEP_REL}/check-independence-actual-runs-step28.md":"b0c63ae491d035fe416effdc7d56f4e7d7e57095a1c12462e9582936f61d08a1",
 f"{STEP_REL}/retrospective-step28.md":"c8ed00ce92dcf79d4380fcda861565a0deb2c99b1d08e808f6c41091ac658722",
 f"{STEP_REL}/retrospective-step28-ready.md":"7b6bfc3b083065ce5ba22c2abe4f64d8b6b6e73ee8696a5f86a05b434fff0a7c",
 f"{STEP_REL}/check-receipt-step28-regression-recheck-ready.md":"249ccdcf14d0e76f398553f28985ad09339a57a08c74fb3b50cf0975059b4e3a",
 f"{STEP_REL}/check-packet-step28-pending-attestation.md":"d3710c5b046b2d25bd9d3805ebae7dc792f598346e9fa4a2d5ab234e47f92781",
 f"{STEP_REL}/logs/verify-step28.log":"068124312f9e426290c78faa807dcd737a5ca0ac929bff55b9dbf73b07558eb0",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step28.log":"2a728129919cd53437a40f5a62d87a6c541121cb0de57b22cf136275b41c44ad",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step28.log":"4ac598c301dfe5318d4ceb55c81fe20f9c0060f9e2aa07ab68599130fd0427e3",
 f"{RV1_REL}/logs/external-checkpoint-copy-round1-step28.log":"9f576ede15666ea880088ae19b219672407991cdf45d4bd6afc5da94a5f8a246",
 f"{RV1_REL}/logs/external-checkpoint-copy-regression-step28.log":"ae0ae805d1e8f4bb563c4df18cff1814a906bafc7b9ae6d61dfafd137bf31d77",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libpendingawait.so","PendingPendingHost"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","fixture-completed-out","fixture-pending-out"}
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
    for m in ("ретроспектива шага 28 завершена","record: `completed`","Outcome (шаг 28): ACCEPTED","retrospective-step28.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step28-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step28.log","external-checkpoint-copy-freeze-step28.log","external-checkpoint-copy-round1-step28.log","external-checkpoint-copy-regression-step28.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in PRUNE_DIRS]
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
