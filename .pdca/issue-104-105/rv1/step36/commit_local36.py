#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 36 only (after ACT closure write).
Narrow explicit manifest: status + plan-step36-boundary + boundary/freeze/
round1 checkpoint logs + accepted step36 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/
host-completed/host-fault/host-cancel/host-race/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipts, preserved dev-failure
logs and sensitivity snapshots, packets/receipts, CHECK r1, scout,
evidence round1, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libownawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step36"
HEAD_BEFORE="1bfac8f95ab788ebdbb5db333193346bb4626e38"
MESSAGE="issue-104-105 Step 36: accepted teardown ownership race (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step36-boundary.md":"96e7f92c9bbe82d9cede5ad4886cf39bb11854d8f28702b4559df9ef9d8ab891",
 f"{STEP_REL}/observation-step36.md":"3057135b36ba94ba9de5bb2c25c4a12269780fe77008887f942e700c65c32b73",
 f"{STEP_REL}/do-report-step36.md":"8b3aa7320b1f4119f94cd61efa083b82c5cfb6ba33f7ffa615090c65461d8952",
 f"{STEP_REL}/compiler/kolt_own_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/host/Program.cs":"1a3722641b6abee57d82dbdf1191d6e1c7782435bf031d225fe68ca50c6a5ba7",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/check-report-step36-r1.md":"ad285990b454836b8a4b744ddac14165e467cc8697f0c9f2605cba7477956fd6",
 f"{STEP_REL}/scout-step36-ownership-record-lifetime.md":"91265ee24fff60f07ba86d8881a8118f9d99b7663936ac416639c555c37065a4",
 f"{STEP_REL}/step36-ownership-record-lifetime-round1.md":"b9f0af02f9ed03564df03f02cf95f6dcbe4152c635411250bcf9c223cdc09b98",
 f"{STEP_REL}/check-report-step36-accepted.md":"1d776da63771c1b71bdcd35e9b2b583e12bdf973d88efb07e59648094dc976b6",
 f"{STEP_REL}/check-independence-actual-runs-step36.md":"ca82638f1edf8ddbd0aed69f5a2c78fd8f29428a02f76cfa74569164598fe648",
 f"{STEP_REL}/retrospective-step36.md":"38098a2a38a287a19f3a3a5ea8ef5aa863ba6b20b569a02b71254af00783430e",
 f"{STEP_REL}/retrospective-step36-ready.md":"9060843cc375a4120307d6749481741fa09cd497230809d812410a191c953bfd",
 f"{STEP_REL}/check-receipt-step36-ready.md":"9a3c473d57d83f961f50e3feacf0704117489ee6d79702d57277e7cfc9d7137f",
 f"{STEP_REL}/check-receipt-step36-recheck-ready.md":"ab401b5f7830ce03261c17be89b1088c99caa20cdf1d9aa88effba888aa5398a",
 f"{STEP_REL}/check-packet-step36-pending-attestation.md":"efa8971b3278f1c81bc2814425b82892928ecde758f5b0163d4d2a26eb8bb957",
 f"{STEP_REL}/logs/verify-step36.log":"c652fea2ce0d2c623d8b526569ac7c59ff54e7162aee55e467cd0abb10a28733",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step36.log":"9fc68529ad9f936ce5f1636389952d43f2341d8db687e1adadaccfa03ebcdf2b",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step36.log":"7026ee8358975302b9f275b27f63ff97419292f7256a7ea53a1eb44125858a6d",
 f"{RV1_REL}/logs/external-checkpoint-copy-round1-step36.log":"cfeaa920ff122123eefdee9dda8b92fac849d3f3a5283cbb9c90197efb3ef616",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libownawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out","host-fault-out","fixture-fault-out","host-cancel-out","fixture-cancel-out","host-race-out","fixture-race-out"}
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
    for m in ("ретроспектива готова к сохранению","record: `completed`","Outcome (шаг 36): ACCEPTED","retrospective-step36.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step36-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step36.log","external-checkpoint-copy-freeze-step36.log","external-checkpoint-copy-round1-step36.log"):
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
