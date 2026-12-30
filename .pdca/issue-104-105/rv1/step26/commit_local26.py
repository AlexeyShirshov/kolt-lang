#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 26 only (after ACT closure write).
Narrow explicit manifest: status + plan-step26-boundary + boundary/freeze/
round1 checkpoint logs + accepted step26 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-pending/host/
inspector sources, canonical generated IR/objects/hosts/descriptor,
reproducible scripts, all run logs incl. round1 binding/scout and
preserved sensitivity snapshots, packets/receipts, CHECK r1+accepted
reports, independence, retrospective ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libtask.so, preserved libtask.so), dotnet build caches
(obj/bin/out trees, build/host-out|fixture-out|inspector-out), the
temporary sensitivity/work duplicate area, __pycache__/core/secrets —
reproducible sources/scripts/logs/IR/objects persist. Canonical .o
objects are included deliberately (accepted native artifacts, as in
prior steps); other ELF binaries are rejected.
Prior accepted #104/#105 inputs are included solely as the accepted
step-26 artefacts listed — no unrelated paths are staged.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, staged/committed blob hashes; stages with git add -f, commits
locally, verifies clean tracked state. No push/fetch/remote/tracking,
no tests, no external refresh, no GitHub changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step26"
HEAD_BEFORE="84ab475fca4be204e7c899d75e1e1676336166f1"
MESSAGE="issue-104-105 Step 26: accepted Task-only Kolt-to-CLR native slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step26-boundary.md":"9a8c5eb17c04d44b385f30709684544b8c2386eeda1926f29cef87c2e28b08ee",
 f"{STEP_REL}/observation-step26.md":"688520dcc326dd60542f78cbcef317417668edd344105863bcb4e2c01cdd2bf6",
 f"{STEP_REL}/do-report-step26.md":"ebe5c0c21bb7d8f41e2ef875f48b749ad041c776e8c3a43c5e2dd085d33a2da4",
 f"{STEP_REL}/compiler/kolt_task_native.py":"0ed87be4c6bfaa38f8ff86b200965422d1c2620bcd70016763f2232a5b164537",
 f"{STEP_REL}/bridge/bridge.c":"eb2b76bc80043ea6751779410f294550a98285d9d265007cfe075011549bcce9",
 f"{STEP_REL}/host/Program.cs":"9fc25b6946529fe4c14a8c0bfd9154d2590d79b46137ba90068f042e1ebc03c7",
 f"{STEP_REL}/fixture-pending/Reader.cs":"2f96a5bb3995d7294fccde43bc0ea513b0bae1aee13a1d68474cc33d120635b5",
 f"{STEP_REL}/check-report-step26-r1.md":"babd8bc61aa9414ca59c0b491a36a7b8422c15d1ee21fe9b2e3d14075b8b6af6",
 f"{STEP_REL}/check-report-step26-accepted.md":"6e42b8dc87b5cba7cd78ca8f8581ff3cda91591db25c2a60ebdb3f095f6aa831",
 f"{STEP_REL}/check-independence-actual-runs-step26.md":"5921e036212c068552e69c42b9a1d3859108e61fa20edb234debc1fa6663bfd0",
 f"{STEP_REL}/retrospective-step26.md":"c0b70cb090655ae384809a3ab1ab7b8f2fbb2a4922f6eb74a86c5375043140a4",
 f"{STEP_REL}/retrospective-step26-ready.md":"d0b8f46ebce6b80b713b48338b0e1eddd05ee4f1cd017515981af6a8fc33b1f5",
 f"{STEP_REL}/check-receipt-step26-ready.md":"2012b75953db67281d9bd584084bd84d28f73e3049edc851ae844bbc9c5ffd6f",
 f"{STEP_REL}/check-receipt-step26-recheck-ready.md":"65c918d5b79714ebc45c886637494751acb2c2a5e8b32efe708cfbfb80f277b4",
 f"{STEP_REL}/check-packet-step26-pending-attestation.md":"75596ae6afa6b39336d53a2431484963a44192e03b66f474442374133c3b0a73",
 f"{STEP_REL}/step26-clr-root-lifecycle-observation.md":"3dc809fbe0b49da0ac07c9d7596474b36e2eb146f9bd2f59894a182d4f6f4ad7",
 f"{STEP_REL}/step26-clr-root-lifecycle-round1.md":"8f00cae859c24834a086796b3db0d39e22c703d172155b2860d541cf4348b3ff",
 f"{STEP_REL}/logs/round1-binding-step26.log":"de704da7b9d400611f6701d91cbe1a27ebb39445cfcb96b7431cfdeb787d1c4f",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step26.log":"c9b5b806b5827e2e2de6e8577184e917f0a6b236ff8348dc2dc880ee71abf62b",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step26.log":"1e623f04d12fe92214f32e2917cbea054084b21f7fb18d65484811c4e5f5e54e",
 f"{RV1_REL}/logs/external-checkpoint-copy-round1-step26.log":"bb962858b418cd707b307960623dfd0921d669d83fabe73087f6aa3daf8aa995",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libtask.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out"}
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
    for m in ("Ретроспектива завершена","record: `completed`","Outcome (шаг 26): ACCEPTED","retrospective-step26.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step26-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step26.log","external-checkpoint-copy-freeze-step26.log","external-checkpoint-copy-round1-step26.log"):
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
