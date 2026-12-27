#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 31 only (after ACT closure write).
Narrow explicit manifest: status + plan-step31-boundary + boundary/freeze
checkpoint logs + accepted step31 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/host/host-completed/host-fault/
inspector sources, canonical generated IR/objects/
descriptor/capability, reproducible scripts, all run logs incl.
regression receipt and preserved sensitivity snapshots, packets/
receipts, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libfaultawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step31"
HEAD_BEFORE="2b7842d99d3b11150af07331fc7fc73db97de8f4"
MESSAGE="issue-104-105 Step 31: accepted Faulted Task across native ABI (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step31-boundary.md":"bdab7f15c64cfe03c9b794638aef4b06e9b8854337e5ba70656f76dfd319cd63",
 f"{STEP_REL}/observation-step31.md":"d82fffcc539cd3c98f79cb77d073e8601bf343dde8450145afecc8052a3bf2d8",
 f"{STEP_REL}/do-report-step31.md":"c507abc1e916c840071a8cc8e264ccca9e4901b02b80cde7dfd346331e5cea89",
 f"{STEP_REL}/compiler/kolt_fault_native.py":"0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
 f"{STEP_REL}/bridge/bridge.c":"e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
 f"{STEP_REL}/host/Program.cs":"042488811dc31d5d9499db5a8a614389f1d49cd46aee36a2317430900beb6c4a",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/check-report-step31-accepted.md":"34c73849027bdf8e1166f47fc4f886d737cabb72c47e2601493849e8eb998360",
 f"{STEP_REL}/check-independence-actual-runs-step31.md":"51d2e600047e1abc3189433ce21a98284d1b152070c6a234ad51ca4622cf47a5",
 f"{STEP_REL}/retrospective-step31.md":"b858286becdf3ba1625aaf359e5125001fa8055679e458e22c2818df24615011",
 f"{STEP_REL}/retrospective-step31-ready.md":"72ca7e63da1686f8d920245b83d7015e90ae8685e3c91b3422731f42b8d9593d",
 f"{STEP_REL}/check-receipt-step31-ready.md":"f51ade87aefee0f9cafa928a473a3e0bc0f536efefa1f03e133a0256c6a08052",
 f"{STEP_REL}/check-packet-step31-pending-attestation.md":"38a58cadbe2b7c0566c113684ad310197e59cae9dc764eae2d794f73c327bac4",
 f"{STEP_REL}/logs/verify-step31.log":"d3a207820a3a18d18d72e9c206cc80870f54efbeb26e0d1c7b57640ea2c7ea75",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step31.log":"18e6b9cf31e3fbf26719046637983f48d658d7619073fccc718b5813c6f6a2c9",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step31.log":"178bb72d725c7d60f77607e2d11479c3e3ba4d221e22e6ebcb4e1ccff29b1718",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libfaultawait.so","libfaultawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out","host-fault-out","fixture-fault-out"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 31): ACCEPTED","retrospective-step31.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step31-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step31.log","external-checkpoint-copy-freeze-step31.log"):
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
