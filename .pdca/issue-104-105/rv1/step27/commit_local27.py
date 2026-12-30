#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 27 only (after ACT closure write).
Narrow explicit manifest: status + plan-step27-boundary + boundary/freeze
checkpoint logs + accepted step27 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/host/host-completed/host-pending/inspector sources,
canonical generated IR/objects/hosts/descriptor/capability,
reproducible scripts, all run logs and preserved sensitivity snapshots,
packets/receipts, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libfastawait.so, preserved libfastawait.so), dotnet build caches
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
STEP_REL=RV1_REL+"/step27"
HEAD_BEFORE="f61ca1d8cb7c9216861c04741368175669532bd6"
MESSAGE="issue-104-105 Step 27: accepted native await fast-path slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step27-boundary.md":"7e0b52d92cd7269367092399f4671b681933f9e9496e9cecc5b45abff2da8807",
 f"{STEP_REL}/observation-step27.md":"eef2d7e527e42122b3db63b607af73b9ae510fcc3b01faa6ebb75ab2ef5dc058",
 f"{STEP_REL}/do-report-step27.md":"0a9d75980f87d67f4bde84460e000f85360159efedeff30e7104b8d973564bf8",
 f"{STEP_REL}/compiler/kolt_fastawait_native.py":"b9c73f7735be6a0478af42b86a192ab2efeb908f842e310b4c5215985f43a8d1",
 f"{STEP_REL}/bridge/bridge.c":"33fabb91fc9c9c903a5a9117c6ca3439ead63c8cce735043a02e020811a0e920",
 f"{STEP_REL}/host/Program.cs":"cbe266078c5da433666078d370227bfa4fd7713b930a4af0534f205fd7eb21e3",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/check-report-step27-accepted.md":"6486bc2871c07cc1733c94c9cb4812b127ec8ac614433f6aa0b0c4030c02854f",
 f"{STEP_REL}/check-independence-actual-runs-step27.md":"18f1092b05f2c7efdc8cb7239fb857ec5c3a2989c27e4c771896bf8becaccdb7",
 f"{STEP_REL}/retrospective-step27.md":"4c81851af1c2366b46659dea2be6ecf082fc18a59536adb01a0b6aa299735e7c",
 f"{STEP_REL}/retrospective-step27-ready.md":"d3de0aa22e9c5bdfd13c4619387a44168ab97469edb9f858c59ce053809a7ead",
 f"{STEP_REL}/check-receipt-step27-ready.md":"5a281d2edd7466ba9062a64a3fc5d0ffbeb386d1b5fa97c165743aab0a50a9b2",
 f"{STEP_REL}/check-packet-step27-pending-attestation.md":"f8452651a7c82284ace3b4ea23182e88dd35dca0ee812fe591bd1db98dfb6ee7",
 f"{STEP_REL}/logs/verify-step27.log":"2f9e3a916e77140757e19973ef3c043dcec2ac65302867489f99d511aa0f33ab",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step27.log":"c65702ee65c35f7f8f62213a46318f115d8d8a5661a9f76af3c4f723ee655348",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step27.log":"5f97e92d025bc9fea273569d34a3008a428571f3efdac397cea23345b4ddb09a",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libfastawait.so"}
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
    for m in ("ретроспектива шага 27 завершена","record: `completed`","Outcome (шаг 27): ACCEPTED","retrospective-step27.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step27-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step27.log","external-checkpoint-copy-freeze-step27.log"):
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
