#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 34 only (after ACT closure write).
Narrow explicit manifest: status + plan-step34-boundary + boundary/freeze
checkpoint logs + accepted step34 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/
host-completed/host-fault/host-cancel/host-race/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipts, preserved dev-failure
logs and sensitivity snapshots, packets/receipts, accepted CHECK verdict,
independence, retrospective ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/liblateawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step34"
HEAD_BEFORE="3a6f370982e2d331b41f43ca3a8f1aadb8b2fe0b"
MESSAGE="issue-104-105 Step 34: accepted late callback after teardown (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step34-boundary.md":"0b38a27f2585d267ff9031dbf5bf98fc8c652adb9cc662399fffb875c114b08c",
 f"{STEP_REL}/observation-step34.md":"2dc02d8c25a4f8c62ae8f1bb90a09fc6a0dd25284972cc450b4305d4ad89bc4c",
 f"{STEP_REL}/do-report-step34.md":"0cce0ea14778224c65ff196a710b7778964121ef3a62f65ced047fec3ff3e6c3",
 f"{STEP_REL}/compiler/kolt_late_native.py":"0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c":"0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/host/Program.cs":"3a633d03dfc1ea05b4edf84880caa22f70f2abfcf52e862721632af47e7e8421",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/check-report-step34-accepted.md":"4baf77a5f3fe3e619cfd73c24f3f89e51e6d6a79647c9666389ab6375c431b93",
 f"{STEP_REL}/check-independence-actual-runs-step34.md":"f3272783fb66a53a3571ef9c2ae8e081a997be87c62e9b39d8e9042ea1db102b",
 f"{STEP_REL}/retrospective-step34.md":"d916c1e04ca3122ce627abe7edacf5ba98ba51f7f54f38436b12508c3fb4f6a5",
 f"{STEP_REL}/retrospective-step34-ready.md":"2caee3e40cc6550b701b11325f0eba8ed4dfca6ac81d9b2fcd71554fe75eedad",
 f"{STEP_REL}/check-receipt-step34-ready.md":"d90218445de391676628e6c3071f7833f5ff92bbb2e5a2085f2db12ce5cb3520",
 f"{STEP_REL}/check-packet-step34-pending-attestation.md":"64b93ddc9069055084a058f6dd0eea422caaffe320427f6d6ffe70b5d918343c",
 f"{STEP_REL}/logs/verify-step34.log":"923a798f41f8229e885905fa868eeea476b5a8e28966a59a8818a3549f00f454",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step34.log":"7d0d70704882c4142187991a6e735ac3aab8d66df5c4899c7af914ba30b56e66",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step34.log":"f2c73a24f877650c8d237770c71b197232e39289965d9a910d652de57b63153f",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","liblateawait.so"}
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
    for m in ("ретроспектива готова к сохранению","record: `completed`","Outcome (шаг 34): ACCEPTED","retrospective-step34.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step34-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step34.log","external-checkpoint-copy-freeze-step34.log"):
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
