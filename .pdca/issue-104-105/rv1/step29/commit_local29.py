#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 29 only (after ACT closure write).
Narrow explicit manifest: status + plan-step29-boundary + boundary/freeze
checkpoint logs + accepted step29 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/host/host-completed/host-pending/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipt and preserved
sensitivity snapshots, packets/receipts, accepted CHECK verdict,
independence, retrospective ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libmigrationawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step29"
HEAD_BEFORE="59a5adef58e6a7efcd758b50e7c4bd2e05c5dd04"
MESSAGE="issue-104-105 Step 29: accepted mandatory same-coroutine A-to-B migration (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step29-boundary.md":"707eaa86dab00aa238a8e5e14bae65c186f9533330b4dc7033d78b9c9e5e532c",
 f"{STEP_REL}/observation-step29.md":"68de16d3b3630f9adb297d44208ed319a309eaad66d34bc33015897510876875",
 f"{STEP_REL}/do-report-step29.md":"251a63150e16caef268740cbc947ad4094eb91acd84436efc4ef81a1c83c6d63",
 f"{STEP_REL}/compiler/kolt_migration_native.py":"e15b1a75a5f163d9d3776e7bf9d90a9ac51ba8187132f74b944b104c599a9306",
 f"{STEP_REL}/bridge/bridge.c":"522e6f079d257287025990471302d14622cad7a44e6546fb745b420b0ba9bd9d",
 f"{STEP_REL}/host/Program.cs":"a204f24e839eaaefeb652c1c876f1b4867d2f69860ed7499b79942fa918eddb2",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/check-report-step29-accepted.md":"daeb58683baf03eb297998e068ee1cd66bce26978d30f0f1aa5a1eed324e46c0",
 f"{STEP_REL}/check-independence-actual-runs-step29.md":"82cc238d13a47d05a7b5b83d9bd5f9d7a5740cf95fdde7f9669f5892a16fc8a2",
 f"{STEP_REL}/retrospective-step29.md":"0164b23cde818b108771b2fd881592adef47fc71d688aa955b7e0c3220d7fbcc",
 f"{STEP_REL}/retrospective-step29-ready.md":"0bd67bd9ad728c73400d2d183bbacdc63a9f1fe79f8327455d8a015c1d8d5191",
 f"{STEP_REL}/check-receipt-step29-ready.md":"9ec3d27fd9ecbdab980a4da9c563ad4cfd1d5352e53f2acd9e53d170d3c4dcdf",
 f"{STEP_REL}/check-packet-step29-pending-attestation.md":"08c9d418bfc2dc64e0f7e80adab8cb532deefc1ca353c56d3ed3136e36a99689",
 f"{STEP_REL}/logs/verify-step29.log":"49228ed9c683c8248b4931df7c034378157f04faac6c6aee0d63f15496b092b6",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step29.log":"d2ccb872a9acbc257a9c2104a9c9e73d65f743c9b603d94c9fb85e51f45ab5dc",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step29.log":"754085170e440d5a19a2e2515e9f013a88bc878683f3ac3771cc994292d9f96c",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libmigrationawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","fixture-completed-out","fixture-pending-out"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 29): ACCEPTED","retrospective-step29.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step29-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step29.log","external-checkpoint-copy-freeze-step29.log"):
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
