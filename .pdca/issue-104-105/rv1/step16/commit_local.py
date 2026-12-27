#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 16 only (after ACT closure write).
Narrow explicit manifest: status + plan-step16-boundary + boundary/freeze/
corrective checkpoint logs + step16 host source/recipe/scripts/logs/reports
(incl. corrected observation + superseded n=1 snapshot) + canonical
run-001 IR/objects/input as durable accepted artifacts. Excludes generated
host executables, duplicate run-002/003 objects, probes/ binaries and
exploratory duplicates, __pycache__ and core dumps. Provisioning log,
Step 15 host, Step 10 object and Step 9 basis are hash-checked only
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
STEP_REL=RV1_REL+"/step16"
HEAD_BEFORE="978340b2195bb5cee1ff4d907aa5d6066cce2027"
OBJ10_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
PLAN_SHA="f9d2baf6d29059b210422f465d708511068cacea6f29d8ab590e14e095a02d39"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
POST_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
HOST15_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
HOST_SHA="f545ec6473bbc397fa2909042d99c837a621cbfbf30143e5dbbbfdcf0bec781f"
OBS_SHA="d6c95384114898a8059487882614d37ff6f865c43814ff266578d7284aa881e0"
OBS_N1_SHA="0420a4fa4c76b8c5b6cef291985c822ae5631d62a9b5e52ccdcf038c678d3cdf"
O0O_SHA="ea72e7f681bb77f4d827dabde4b16a14270cffc4a1c96f82f990c64af258fd05"
O2O_SHA="b711a61c655b1b2fe92036e0d38356441a85caa699fed7072cc642de793aa401"
MESSAGE="issue-104-105 Step 16: accepted O0/O2 direct comparison, corrective report (ACT closed)"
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
    for m in ("Ретроспектива завершена","record: `completed`","Outcome (шаг 16, corrective attempt): ACCEPTED","retrospective-step16.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={STATUS_REL:None,
      f"{RV1_REL}/plan-step16-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{RV1_REL}/step10/obj/suspend_read_104.o":OBJ10_SHA,
      f"{RV1_REL}/step15/src/host.cpp":HOST15_SHA,
      f"{STEP_REL}/src/host.cpp":HOST_SHA,
      f"{STEP_REL}/observation-step16.md":OBS_SHA,
      f"{STEP_REL}/observation-step16-n1-superseded.md":OBS_N1_SHA,
      f"{STEP_REL}/build/run-001/o0.o":O0O_SHA,
      f"{STEP_REL}/build/run-001/o2.o":O2O_SHA,
      f"{RV1_REL}/step9/src/gen.cpp":GEN_SHA,
      f"{RV1_REL}/step9/ir/post-lowering.ll":POST_SHA}
    for rel,want in expects.items():
        if want and sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step16-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step16.log","external-checkpoint-copy-freeze-step16.log","external-checkpoint-copy-corrective-step16.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","build","probes")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): continue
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
