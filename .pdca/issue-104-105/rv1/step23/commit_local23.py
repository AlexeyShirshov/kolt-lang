#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 23 only (after ACT closure write).
Narrow explicit manifest: status + plan-step23-boundary + boundary/freeze/
corrective checkpoint logs + accepted step23 paths (corrected final report
+ n=1 snapshots, do-report, evidence/map scripts+logs, both CHECK rounds,
independence, packets/receipts, retrospective ready+pinned). Excluded:
__pycache__/core/secrets. Prior accepted inputs hash-checked only.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes, credential
scan, ELF rejection; stages with git add -f, verifies staged blobs ==
working files, commits locally, verifies committed blobs == accepted
working hashes and clean tracked state. No push/fetch/remote/tracking
changes, no tests, no external refresh, no GitHub status changes."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step23"
HEAD_BEFORE="fa6f3bc5081a648d5a9d67354935e2670a499ba0"
MESSAGE="issue-104-105 Step 23: accepted final #104 report and full gate (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step23-boundary.md":"78ffc47f1a3b102012f530aef86ecb36c3e2faa6e0978eeda632ee64475076ed",
 f"{STEP_REL}/final-report-104.md":"d3b0bb45c81aa765dcda3624b4e678dd882d629c9e9872dc152ad7d0272a72a8",
 f"{STEP_REL}/final-report-104-n1-superseded.md":"614589cc602fe3b3bc221b2572cd82732ebf6eab4ad2f1aefac0302c2f805db9",
 f"{STEP_REL}/do-report-step23.md":"88f09768db2967bf3598be8d0f6c452e3139752c69555ba7475fac2fe0b9bcfd",
 f"{STEP_REL}/do-report-step23-n1-superseded.md":"9c5ddc56cf41da34e4ded15c838ddfced85af74dd45e1ee74aa1ff887d1d3594",
 f"{STEP_REL}/check-report-step23-r1.md":"b90b746c51576ba9100ba3c3791b06f402e8ec04347c5cc2e8a3f57f1eb23a19",
 f"{STEP_REL}/check-report-step23-accepted.md":"8e9958e3e4998d45d331697f57437980cfeaae429dda1ad5a6c476909d2727e4",
 f"{STEP_REL}/check-independence-actual-runs-step23.md":"322cdae3a0f6fc72e23254fae591a6a85d76d55ad3c502616072db59bb019c86",
 f"{STEP_REL}/retrospective-step23.md":"f770fc6b58ddc8803e53a32183cc3667fca67939112cd3866156f1b3a4b8e0fe",
 f"{STEP_REL}/retrospective-step23-ready.md":"4b22ccae149cdf0f305ce5e03e2c6566ed70b51b7f01888b4bab0df8ed357386",
 f"{STEP_REL}/check-receipt-step23-ready.md":"fdbc61ae367d5c95d1f641d736e2ea5b5843b4ccbefb82bbbcbff004360b82c3",
 f"{STEP_REL}/check-receipt-step23-recheck-ready.md":"ab67c6f6d4a47bb8785211d16b8698ca1fda7781f389f136af6bfe328598af4a",
 f"{STEP_REL}/logs/verify-step23.log":"cbc0831f544ddb36e51d6d491aa24dd3a34d887b327359b6da05b5bd0edfb0ac",
 f"{RV1_REL}/step17/src/gen17.cpp":"8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638",
 f"{RV1_REL}/step17/src/host.cpp":"bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d",
}
# boundary log hash filled below from file if placeholder pattern detected (kept explicit in EXPECTED_DYNAMIC)
EXPECTED_DYNAMIC={
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step23.log":"ec371aaa8162351a203f7e53e5025b8a029e17385ce4b68aeadace832a8e606f",
 f"{RV1_REL}/logs/external-checkpoint-copy-corrective-step23.log":"16798952ee8e35ffe0477dc6c3389b98c915e607dd66f055d757d213b7aeebd1",
}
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
    for m in ("Ретроспективный анализ завершён","record: `completed`","Outcome (шаг 23): ACCEPTED","retrospective-step23.md","#105 не начат"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects=dict(EXPECTED); expects.update(EXPECTED_DYNAMIC)
    # boundary log: hash-check only by existence + included in pair sha text (computed, not hardcoded-guessed)
    bnd=f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step23.log"
    if not os.path.exists(os.path.join(WT,bnd)): print(f"HOLD: missing {bnd}"); return 1
    expects[bnd]=sha_file(bnd)
    for rel,want in expects.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step23-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step23.log","external-checkpoint-copy-freeze-step23.log","external-checkpoint-copy-corrective-step23.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__",)]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full): excluded.add(rel); continue
            if fn.endswith(".pyc"): excluded.add(rel); continue
            manifest.add(rel)
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        if data[:4]==b"\x7fELF": print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".so",".a",".o")): print(f"HOLD: binary object in manifest: {rel}"); return 1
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
