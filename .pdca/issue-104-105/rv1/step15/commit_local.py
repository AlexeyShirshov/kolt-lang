#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 15 only (after ACT closure write).
Narrow explicit manifest: status + plan-step15-boundary + boundary/freeze
checkpoint logs + step15 adapter source/recipe/scripts/logs/reports,
excluding generated executables (any build/ dir), probes/ exploratory
binaries, __pycache__, duplicates and core dumps. Provisioning log,
accepted Step 14/13/5 hosts, Step 10 object and Step 9 basis are
hash-checked only (already tracked / retained unchanged), not re-added.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, ELF/binary rejection for every manifest path; stages
with git add -f, verifies staged blobs == working files, commits
locally, verifies committed blobs == accepted working hashes.
No push, no fetch, no remote/tracking changes, no tests, no external
refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP15_REL=RV1_REL+"/step15"
HEAD_BEFORE="508c91a52389efb1ba2b86767f08878df860b7b4"
OBJ10_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
PLAN_SHA="9052ef61b6462ad610b57fa264d72eb53dfa106e11ff22543c19a9bb86d543dc"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
POST_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
HOST14_SHA="93677b7f3633014040788e9df9e4dce3f09f3a6a80177b817440b63c6b918a6b"
HOST13_SHA="7c0433e1dcea4624db1e98f5c5c6f5cb9b37880a395ac45f2d63cdcc6ee0aab7"
HOST5_SHA="d354f915a0082ad2bbdd7eca887f8db9e3adf6d9577f6acc6528433adcbb3169"
HOST_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
MESSAGE="issue-104-105 Step 15: accepted native handoff both orderings (ACT closed)"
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 15): ACCEPTED","retrospective-step15.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={STATUS_REL:None,
      f"{RV1_REL}/plan-step15-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{RV1_REL}/step10/obj/suspend_read_104.o":OBJ10_SHA,
      f"{RV1_REL}/step14/src/host.cpp":HOST14_SHA,
      f"{RV1_REL}/step13/src/host.cpp":HOST13_SHA,
      f"{RV1_REL}/step5/src/host.cpp":HOST5_SHA,
      f"{RV1_REL}/step15/src/host.cpp":HOST_SHA,
      f"{RV1_REL}/step9/src/gen.cpp":GEN_SHA,
      f"{RV1_REL}/step9/ir/post-lowering.ll":POST_SHA}
    # provisioning log, Step 14/13/5 hosts, Step 10 object and Step 9
    # basis are hash-checked here but already tracked in HEAD; NOT in manifest.
    for rel,want in expects.items():
        if want and sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step15-boundary.md"}
    manifest.add(f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step15.log")
    manifest.add(f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step15.log")
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP15_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","build","probes")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): continue
            if not os.path.isfile(full) or os.path.islink(full): continue
            manifest.add(rel)
    manifest=sorted(manifest)
    dot_o=[r for r in manifest if r.endswith(".o")]
    if dot_o: print(f"HOLD: manifest contains .o (Step 10 object must not be re-added): {dot_o}"); return 1
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        if data[:4]==b"\x7fELF": print(f"HOLD: ELF binary in manifest: {rel}"); return 1
        if "/build/" in rel or "/probes/" in rel or rel.endswith((".o",".so",".a")):
            print(f"HOLD: binary/build/probe in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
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
