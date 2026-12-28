#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 38 only (after ACT closure write).
Narrow explicit manifest: status + plan-step38-boundary + boundary/freeze
checkpoint logs + accepted step38 paths (observation final + n1/n2
snapshots, do-report, isolated compiler, native bridge, .kolt samples,
fixture-completed/fixture-pending/fixture-cancel, canonical host +
host-completed/host-cancel, quiet costhost + host-cost-completed/
host-cost-pending, inspector sources, canonical generated IR/objects/
descriptor/capability, reproducible scripts incl. corrective/freeze/
ready builders, all run logs incl. 800 cost-runs and preserved
dev-failure logs, packets/receipts of all attempts, CHECK r1/r2,
transport blocker, accepted verdict, independence, retrospective
ready+pinned).
Excluded: shared library build/libcostawait.so, dotnet build caches
(obj/bin/out trees, build/*-out), __pycache__/core/secrets/duplicates —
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
STEP_REL=RV1_REL+"/step38"
HEAD_BEFORE="3d3f70aeffffb5a791ba7bd175c7a718d532781f"
MESSAGE="issue-104-105 Step 38: accepted await-cost comparison (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step38-boundary.md":"f51a308e373e05c5d76349c88692f614ee458ffb561a72aa56c13ed6d685c66f",
 f"{STEP_REL}/observation-step38.md":"bc794f6779746c5fed8b38cb7c0cde41fac6a302992b7b367c8bcd14db3c4d18",
 f"{STEP_REL}/do-report-step38.md":"8241b30abaed6ea58586e2fc15e6ef9dd98da70c2b773ff85962d822c7a8138e",
 f"{STEP_REL}/compiler/kolt_cost_native.py":"7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c":"b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 f"{STEP_REL}/costhost/Program.cs":"5889fd4a49f8e722c22de65e47de177e21c0131e0a41e6bbcc98dff302998fb9",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/check-report-step38-accepted.md":"f582da854b140bcc6409f5fb3e0ecfe02cd990fc63fa5a88141f023f6fbb2db4",
 f"{STEP_REL}/check-independence-actual-runs-step38.md":"265cdee3a5d888627e3aca2caacee90cfe1ba27812d33956515e5ecb1dee4bc2",
 f"{STEP_REL}/retrospective-step38.md":"9189a8216ebbaa5ef4acced3f4a29ef30922626fca2dbc579f136ac3aa5a1c59",
 f"{STEP_REL}/retrospective-step38-ready.md":"04565973d5512549ae4c25abbd5bd8f69d344fed33e4a630863aac842da1dba5",
 f"{STEP_REL}/check-receipt-step38-final-recheck-ready.md":"fd915b34725824480ec89475817a98366740d43e2b0b464c5d5e4868db1372f3",
 f"{STEP_REL}/check-packet-step38-pending-attestation.md":"f4d63290074a1d2e9316e28d43330d16f64eb7182651b2201d8bb2ee0f476262",
 f"{STEP_REL}/logs/verify-step38.log":"e014785cea4eacb1a36bebd2d30f03b0f028eccf29f60870d362a640a153923c",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step38.log":"a35a991c15de153c914de1f139c735d15e9dfc6f3bd9929b7aa294a2ba956eea",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step38.log":"f3209fd2114ecdd839172ed6e878404b3a0e0c72cb46e26f7a438ebd01ac0c02",
}
EXCLUDE_NAMES={"libcostawait.so"}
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
    for m in ("retrospective: complete","record: `completed`","Outcome (шаг 38): ACCEPTED","retrospective-step38.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step38-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step38.log",):
        manifest.add(f"{RV1_REL}/logs/{lg}")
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
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc")): print(f"HOLD: binary object in manifest: {rel}"); return 1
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
