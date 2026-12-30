#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 22 only (after ACT closure write).
Narrow explicit manifest: status + plan-step22-boundary + boundary/freeze
checkpoint logs + accepted step22 paths (gen22/host22 sources, canonical
raw/O0/O2 IR and O0/O2 objects, build/verify/compat + bookkeeping scripts,
observation/do-report, CHECK/independence/pending+ready packets/
retrospective-ready + pinned retrospective, logs). Excluded: generated
host/gen executables, kernel_ref.o duplicate, __pycache__/core/secrets.
#62 and prior accepted inputs are hash-checked only (already tracked /
retained unchanged), not re-added. Verifies root/HEAD/branch, ACT-closed
markers, accepted hashes, credential scan, ELF rejection (except the two
canonical relocatable objects); stages with git add -f, verifies staged
blobs == working files, commits locally, verifies committed blobs ==
accepted working hashes. No push, no fetch, no remote/tracking changes,
no tests/builds, no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step22"
HEAD_BEFORE="ee8e4481942447b6c81e24b2d42489c70ef87876"
PLAN_SHA="6936d90d30e541f1e7141260e1b0f1f44f1591ad5724f353c54965f027eae7a5"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
GEN22_SHA="2c05f3bdfbce2e4f4cb380a08de19c9f00409d640bc06a319937e262c06d06c6"
HOST22_SHA="2500611c1dbf2a281a7723b46a73fcb6991c0919f61687ab0638726be2ed88ce"
RAWIR_SHA="552105a9c88af6183a96dbe24fad9fbb5453d2eb69f468d6a3fc271943e5a3b0"
O0O_SHA="b1b7defae9af339ac75a188e043a1dcfd70ad310000d9689e16b42dc299de644"
O2O_SHA="66debef684559f11ad8ad32516543a23d4019b68019debeeaaf00fabef41bfdc"
OBS22_SHA="f6ff696a941efca2164696238ed1630d110546c7ebeff1f5617148220ea03873"
KERNELC_SHA="66c775cc5b606c44f7e0f7371b8b213f208e6ae5ff9cdccedafe03607f43e224"
PROGRAM62_SHA="7fa0ae130b63b2c0c618f262202831bdd8a3bbabb51ed57d4d5de954936ece3f"
REPORT62_SHA="175f13a8e728d99536fb2ad2447916a1f857a7a284b430619b95d2f688309767"
GEN17_SHA="8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
HOST17_SHA="bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
MESSAGE="issue-104-105 Step 22: accepted synchronous native baseline kernel (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXCLUDE_EXACT={
 f"{STEP_REL}/build/host_verify_o0", f"{STEP_REL}/build/host_verify_o2",
 f"{STEP_REL}/build/host_timing_o0", f"{STEP_REL}/build/host_timing_o2",
 f"{STEP_REL}/ir/gen22", f"{STEP_REL}/build/kernel_ref.o",
}
ALLOW_ELF={f"{STEP_REL}/build/o0.o", f"{STEP_REL}/build/o2.o"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 22): ACCEPTED","retrospective-step22.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={
      f"{RV1_REL}/plan-step22-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{STEP_REL}/src/gen22.cpp":GEN22_SHA,
      f"{STEP_REL}/src/host22.cpp":HOST22_SHA,
      f"{STEP_REL}/ir/sync_kernel.ll":RAWIR_SHA,
      f"{STEP_REL}/build/o0.o":O0O_SHA,
      f"{STEP_REL}/build/o2.o":O2O_SHA,
      f"{STEP_REL}/observation-step22.md":OBS22_SHA,
      ".pdca/issue-62/rv1/gc/kernel.c":KERNELC_SHA,
      ".pdca/issue-62/rv1/gc/Program.cs":PROGRAM62_SHA,
      ".pdca/issue-62/rv1/gc/report.md":REPORT62_SHA,
      f"{RV1_REL}/step17/src/gen17.cpp":GEN17_SHA,
      f"{RV1_REL}/step17/src/host.cpp":HOST17_SHA,
    }
    for rel,want in expects.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step22-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step22.log","external-checkpoint-copy-freeze-step22.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__",)]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if rel in EXCLUDE_EXACT: excluded.add(rel); continue
            if fn.startswith("core") or fn.endswith(".core"): excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full): excluded.add(rel); continue
            if fn.endswith(".pyc"): excluded.add(rel); continue
            manifest.add(rel)
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        if data[:4]==b"\x7fELF" and rel not in ALLOW_ELF: print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".so",".a")): print(f"HOLD: binary in manifest: {rel}"); return 1
        if rel.endswith(".o") and rel not in ALLOW_ELF: print(f"HOLD: non-canonical object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel: print(f"HOLD: pycache in manifest: {rel}"); return 1
        text=data.decode("utf-8",errors="ignore")
        for pat in CRED:
            if pat.search(text): print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    print(f"manifest_count={len(manifest)} excluded={sorted(excluded)}")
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
