#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 9 only (after ACT closure write).
Narrow explicit manifest: status + plan-step9-boundary + provisioning log
+ boundary/freeze checkpoint logs + step9 source/IR/scripts/logs/probes,
excluding generated binaries named `gen`, ir/run-006 duplicate dir,
__pycache__/build. Verifies root/HEAD/branch, ACT-closed markers, accepted
hashes (gen/pre/post/plan/provisioning), credential scan, ELF rejection;
stages with git add -f, verifies staged blobs == working files, commits
locally, verifies committed blobs == accepted working hashes. No push,
no fetch, no remote/tracking changes, no tests, no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP9_REL=RV1_REL+"/step9"
HEAD_BEFORE="23aae832347dfe257dc92bf3c0d0e12037a05f44"
GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
PRE_SHA="9981efbd43798b5a5d0e2ff35f37c20dde65b3de3b289cc117e6356c803ea18e"
POST_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
PLAN_SHA="fc1994ad1c7b232b2bfd3de95ac7f102e64347c3a8beddc1a3bf95ef7199be96"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
MESSAGE="issue-104-105 Step 9: accepted LLVM IRBuilder coroutine lowering (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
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
    status_text=open(os.path.join(WT,STATUS_REL)).read()
    for m in ("Ретроспектива шага 9 завершена","record: `completed`","Outcome (шаг 9): ACCEPTED","retrospective-step9.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={STATUS_REL:None,
      f"{RV1_REL}/plan-step9-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{STEP9_REL}/src/gen.cpp":GEN_SHA,
      f"{STEP9_REL}/ir/pre-lowering.ll":PRE_SHA,
      f"{STEP9_REL}/ir/post-lowering.ll":POST_SHA}
    for rel,want in expects.items():
        if want and sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest=set(expects)
    manifest.add(f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step9.log")
    manifest.add(f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step9.log")
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP9_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","build")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn=="gen": continue
            if rel.startswith(STEP9_REL+"/ir/run-006/"): continue
            if not os.path.isfile(full) or os.path.islink(full): continue
            manifest.add(rel)
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        if data[:4]==b"\x7fELF": print(f"HOLD: ELF binary in manifest: {rel}"); return 1
        if "/build/" in rel or rel.endswith((".o",".so",".a")) or os.path.basename(rel)=="gen":
            print(f"HOLD: binary/build in manifest: {rel}"); return 1
        text=data.decode("utf-8",errors="ignore")
        for pat in CRED:
            if pat.search(text): print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    print(f"manifest_count={len(manifest)}")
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
