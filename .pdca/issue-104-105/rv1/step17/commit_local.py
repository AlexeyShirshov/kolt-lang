#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 17 only (after ACT closure write).
Narrow explicit manifest: status + plan-step17-boundary + boundary/freeze/
corrective checkpoint logs + step17 generator/host sources/recipe/scripts/
logs/reports (incl. corrected observation + superseded n=1 snapshot) +
canonical run-001 IR/objects/input and ir/ pre/post as durable accepted
artifacts. Excludes generated host executables, duplicate run-002/003
objects, probes/ binaries, ir/gen binary and exploratory duplicates,
__pycache__ and core dumps. Provisioning log, Step 16 host, Step 10 object
and Step 9 basis are hash-checked only
(already tracked / retained unchanged), not re-added.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, ELF rejection except the two canonical objects; stages
with git add -f, verifies staged blobs == working files, commits
locally, verifies committed blobs == accepted working hashes.
No push, no fetch, no remote/tracking changes, no tests, no external
refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step17"
HEAD_BEFORE="708961da585d796a4e87c955e0f006bb785ff450"
OBJ10_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
PLAN_SHA="e481311dfa723b90cf8194d81bcbd0af2d089e887418a7741c56846d43b9a588"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
GEN17_SHA="8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
POST17_SHA="8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
HOST16_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"
HOST_SHA="bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
OBS_SHA="9ea76ae29f5afafb6cca2fa09650c1da356fa958a738cdef40814332f641632b"
OBS_N1_SHA="43ee9334cf44c8d8641bb062d558340e7b977973a4726be35ed9781264d9d17c"
O0O_SHA="f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0"
O2O_SHA="63145f9361d6d7e90052e724b8ce8d878ffb824fde2c33943249c063a877c925"
MESSAGE="issue-104-105 Step 17: accepted 8-cell indirect matrix, corrective report (ACT closed)"
CANON_OBJ={f"{STEP_REL}/build/run-001/o0.o", f"{STEP_REL}/build/run-001/o2.o"}
CANON_EXTRA={f"{STEP_REL}/build/run-001/o0.ll", f"{STEP_REL}/build/run-001/o2.ll", f"{STEP_REL}/build/run-001/input.txt"} | CANON_OBJ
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
    for m in ("Ретроспектива завершена","record: `completed`","Outcome (шаг 17, corrective attempt): ACCEPTED","retrospective-step17.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={STATUS_REL:None,
      f"{RV1_REL}/plan-step17-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{RV1_REL}/step10/obj/suspend_read_104.o":OBJ10_SHA,
      f"{RV1_REL}/step16/src/host.cpp":HOST16_SHA,
      f"{STEP_REL}/src/host.cpp":HOST_SHA,
      f"{STEP_REL}/src/gen17.cpp":GEN17_SHA,
      f"{STEP_REL}/ir/post-lowering.ll":POST17_SHA,
      f"{STEP_REL}/observation-step17.md":OBS_SHA,
      f"{STEP_REL}/observation-step17-n1-superseded.md":OBS_N1_SHA,
      f"{STEP_REL}/build/run-001/o0.o":O0O_SHA,
      f"{STEP_REL}/build/run-001/o2.o":O2O_SHA,
      f"{RV1_REL}/step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
      f"{RV1_REL}/step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"}
    for rel,want in expects.items():
        if want and sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step17-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step17.log","external-checkpoint-copy-freeze-step17.log","external-checkpoint-copy-corrective-step17.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","build","probes")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): continue
            if rel.endswith("/ir/gen"): continue
            if not os.path.isfile(full) or os.path.islink(full): continue
            manifest.add(rel)
    manifest |= CANON_EXTRA
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_canon_obj = rel in CANON_OBJ
        if data[:4]==b"\x7fELF" and not is_canon_obj: print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if "/build/" in rel and rel not in CANON_EXTRA:
            print(f"HOLD: non-canonical build path in manifest: {rel}"); return 1
        if "/probes/" in rel: print(f"HOLD: probe path in manifest: {rel}"); return 1
        if rel.endswith((".so",".a")) or (rel.endswith(".o") and not is_canon_obj):
            print(f"HOLD: binary in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if is_canon_obj: continue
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
