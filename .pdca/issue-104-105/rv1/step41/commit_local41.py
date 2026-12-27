#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 41 only (after ACT closure write).
Narrow explicit manifest: status + plan-step41-boundary + boundary/freeze
checkpoint logs + accepted step41 paths (observation/do-report final,
n1 snapshots, CHECK r1/recheck/accepted, independence, retrospective
ready+pinned, sources host/inspector/control/IR, reproducible scripts
incl. corrective/evidence/ready builders, all run logs incl. preserved
dev-failure logs, packets/receipts of all rounds). Excluded: shared
libraries (libsyncbase.so in build and snapshot copies), snapshot status
duplicate, native control executable + bitcode, dotnet build caches
(obj/bin/out trees, build/*-out incl. measured host-out), __pycache__/core
/secrets — reproducible sources/scripts/logs/IR persist; canonical
kernel.o object included deliberately; other ELF rejected.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step41"
HEAD_BEFORE="e0cf3fa41cb100cb7d3f924757c9a78bc2aa1139"
MESSAGE="issue-104-105 Step 41: accepted ordinary P/Invoke vs native-only baseline (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step41-boundary.md":"1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3",
 f"{STEP_REL}/observation-step41.md":"023a8646beb3aa92d1878d3da39a2724128146cd3df83a91a4c0c797636afc0b",
 f"{STEP_REL}/do-report-step41.md":"2f60b563cd5e96bfe670ea91fc2a462cdcd94451a742e228c847da3e7e656d84",
 f"{STEP_REL}/src/kernel.ll":"a63359b83bfa52bedc51869414ba24058c376671a7d28f75503470b2c8cc9dda",
 f"{STEP_REL}/src/control.c":"d67d2c6846bb9b1b97b2131d3e602f7c086622dc4ccc4188aee67de41bb8fb6b",
 f"{STEP_REL}/host/Program.cs":"2fd46c13cc5267663465578ce36c1023476727b283b3a6ece09ad4121787517c",
 f"{STEP_REL}/build/kernel.o":"fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92",
 f"{STEP_REL}/check-report-step41-r1.md":"ad78364af64f01e3996f4ed2ec1712bdd8fcb77d94960528729d1e595f5e935b",
 f"{STEP_REL}/check-recheck-step41-n2.md":"baa1e59bf4b2c5e2a80ce11932b7138f483ffe6b6523222e41891173df978502",
 f"{STEP_REL}/check-report-step41-accepted.md":"80faf96c2dc44f797bd5304c80d26dfe088e603064a7254b4da1fbc809645cf0",
 f"{STEP_REL}/check-independence-actual-runs-step41.md":"190e935a63212eddd801c3fece0fd79a91c25fe85f52793180f7e99a9320743f",
 f"{STEP_REL}/retrospective-step41.md":"3af2a23ebdcb6d56be9c33466ae9ce8296525d2fbf04c6c9b51244e263632726",
 f"{STEP_REL}/retrospective-step41-ready.md":"d95eeb8ce755a822de03df063c22734a35c5eca6ed37a334aa67a0a4de5b090b",
 f"{STEP_REL}/check-receipt-step41-ready.md":"d1399cdfe80f859da2741ee12d0abc580107c168117eb2871812d2004b27616c",
 f"{STEP_REL}/check-receipt-step41-recheck-n2-ready.md":"12013650b00c4559a2f21d1f70d0ebcd0bfc3baf65ebf650384e5560d5f6dbca",
 f"{STEP_REL}/check-receipt-step41-recheck-round2-ready.md":"0c697156710c13a65c5a2b859cbf15b9fcb950918eb7b54598959e021703b7d2",
 f"{STEP_REL}/check-packet-step41-n2r2-pending-attestation.md":"a373c5db6403980f28849626f32c40e4eb634a037a47aa6c84b57ad0697bb66a",
 f"{STEP_REL}/logs/verify-step41.log":"313b630018a67f6ec648cc65dc9cb317e3c84743f8773bb07912532d0908de8c",
 f"{STEP_REL}/logs/verify-step41-n2.log":"ba4331727db13cf7e31ff8184a0533be3d6fe15cd11ad150016d249377c7414a",
 f"{STEP_REL}/logs/verify-step41-round2.log":"d0084716b1152dc12337ec9bd5687beb5c9076aee3468fabc89b1b287c8d1e33",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step41.log":"446fba03ac0148e96acdb16a08bb8083c34bd0f3dcc61ce58ffdb242c01bf81b",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step41.log":"54cd9a3b324d321811ae97fdaccb1ab881b4bb0e119362de385a15e3d54711ee",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step41-n2.log":"2e03c41622163c14f9ebd94cce9993f32e0f1755f682cfeecccbe300d851d135",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step41-round2.log":"affe1606cba7d1078bf74b2be9fb9e1db07de8a68aa945c0520ffcc4cf03d47a",
 f"{STEP_REL}/n1-snapshots/manifest.log":"795ee358ef4479bc877da68d9a3a9d56b0f44b4a6c81f4a7f2b5c6dadd925435",
}
EXCLUDE_NAMES={"libsyncbase.so","build__libsyncbase.so","control","build__control","kernel.opt.bc","status-n1-frozen.md","build__kernel.o"}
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
    for m in ("ретроспектива шага 41 завершена","record: completed","Outcome (шаг 41): ACCEPTED","retrospective-step41.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step41-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step41.log"}
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","obj","bin","out") and not d.endswith("-out")]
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
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc")): print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/obj/" in rel: print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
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
