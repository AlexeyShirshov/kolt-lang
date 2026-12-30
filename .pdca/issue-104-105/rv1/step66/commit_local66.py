#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 66 only (after ACT closure write).
Narrow explicit manifest: status + plan-step66-boundary + boundary/freeze
checkpoint logs + accepted step66 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Step 32/65, fixtures byte-identical to Step 32/65 (no new fixture),
host/cancel-host/fault-host/completed-host/inspector sources with
cancelbefore mode, canonical migrationawait IR/object + capability +
metadata descriptor, reproducible scripts, text logs incl. first-failed*).
Excluded: shared libraries (libcancelawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step66.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step66"
HEAD_BEFORE="62a382e34a12277bc9cb7db3db72636b308337cc"
MESSAGE="issue-104-105 Step 66: accepted early-cancel-before-ack slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step66-boundary.md": "1f7609b53a135a16b475835f666181ff7e9e0fcc8f9e44169ecc3735e8500dfb",
 f"{STEP_REL}/observation-step66.md": "81ad68263913728bd32a5686a122ee136231d9b5f0d4622ed29a0532dbe12d2a",
 f"{STEP_REL}/do-report-step66.md": "b34463defe39e21083e3e645345c9452209a77fb07045850bd1ee2b998783baa",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/host/Program.cs": "6a4b3225189c976faeac5186ab08a90f497cf6014ecc36cecc5642d03a40edc3",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "ef079f78a70484556999379d1e5c0137bb4dd65db9bfb1d5950eb7e284dfe70b",
 f"{STEP_REL}/build/migrationawait.o": "9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc",
 f"{STEP_REL}/build/cancelawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step66-accepted.md": "2486a0864da314a1929d2d3418966fbb312d39351ecd315f2d9bec0c6f53cd21",
 f"{STEP_REL}/check-independence-actual-runs-step66.md": "ab488646b64fa413a4f3fca95c45beb4d42cf0c4da419905135ed4634474b7de",
 f"{STEP_REL}/retrospective-step66.md": "718a978560532d017b21738544cd5492046e6b7165cce276be54cc8b532c9867",
 f"{STEP_REL}/retrospective-step66-ready.md": "fb4c741b0c75834873c7e6718222c5bdc1574aa2546621da4df978c010519088",
 f"{STEP_REL}/check-receipt-step66-ready.md": "c614eaa73b934c7c41f572065408b015f37db205014335840f71b672843edfe8",
 f"{STEP_REL}/check-packet-step66-pending-attestation.md": "4083bfacbc0f83ee84ac6729d5755ac189b9f11cdc8e544934cd954ca5f5a9f5",
 f"{STEP_REL}/logs/verify-step66.log": "fe0723c7fe93bffdbd80c80de19fe96d0408c10a9eb791aa3df71f5c9d7d4ed1",
 f"{STEP_REL}/logs/compat-step66.log": "2fa98cd5a0cae3c6790f09d46350aa965eef0769b9f9c45ca59611be27dfe205",
 f"{STEP_REL}/logs/task-start-compat-step66.log": "807ee6f2f4d973f3a86fef7de2d54cc50cff33f9ffdcc10f27be79a66da2cddf",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step66.log": "36ad28dd03a7594e7a2752a3996b739ce6f4e5d6cc3b1fa8ea522a1f152eeff8",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step66.log": "0a6fc1a40d4b79a66918eb3897604a175d5bbba2cc290e89d7e002065e268543",
}
EXCLUDE_EXT=(".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")
BUILD_EXTRAS=["build/migrationawait.o","build/migrationawait.ll","build/migrationawait-lowered.ll","build/cancelawait-capability.json","build/metadata-descriptor.json"]
def git(args, check=True):
    p=subprocess.run(["git"]+args, cwd=WT, capture_output=True)
    if check and p.returncode!=0:
        print(f"git {' '.join(args)} FAILED exit={p.returncode} stderr={p.stderr.decode(errors='ignore').strip()}"); sys.exit(1)
    return p
def gitt(args):
    return git(args).stdout.decode().strip()
def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()
def sha_file(rel):
    return sha_bytes(open(os.path.join(WT,rel),"rb").read())
def main():
    out_lines=[]
    def log(*a):
        s=" ".join(str(x) for x in a)
        out_lines.append(s)
        print(s)
    assert gitt(["rev-parse","--show-toplevel"])==WT
    assert gitt(["rev-parse","HEAD"])==HEAD_BEFORE
    assert gitt(["branch","--show-current"])=="experiment/104-105-native-async"
    status_text=open(os.path.join(WT,STATUS_REL),encoding="utf-8").read()
    for m in ("ретроспектива шага 66 завершена","`record: completed`","Outcome (шаг 66): ACCEPTED","retrospective-step66.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step66-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step66.log"}
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","obj","bin","out","build") and not d.endswith("-out")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"):
                excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full):
                excluded.add(rel); continue
            if fn.endswith(EXCLUDE_EXT):
                excluded.add(rel); continue
            manifest.add(rel)
    for extra in BUILD_EXTRAS:
        manifest.add(f"{STEP_REL}/{extra}")
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_obj=rel.endswith(".o")
        if data[:4]==b"\x7fELF" and not is_obj:
            print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")):
            print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"):
            print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/obj/" in rel:
            print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
        if not is_obj:
            text=data.decode("utf-8",errors="ignore")
            for pat in CRED:
                if pat.search(text):
                    print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    log(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
    for rel in sorted(excluded):
        log(f"  EXCLUDED {rel}")
    for rel in manifest:
        log(f"  {rel} sha256={sha_file(rel)}")
    pre=gitt(["diff","--cached","--name-only"]).split()
    if pre:
        print(f"HOLD: pre-staged paths exist: {pre}"); return 1
    git(["add","-f","--"]+manifest)
    staged=sorted(gitt(["diff","--cached","--name-only"]).split())
    if staged!=manifest:
        print(f"HOLD: staged != manifest\nstaged={staged}\nmanifest={manifest}"); git(["reset","-q"]); return 1
    for rel in manifest:
        blob=git(["show",":"+rel]).stdout
        if sha_bytes(blob)!=sha_file(rel):
            print(f"HOLD: staged blob != working {rel}"); git(["reset","-q"]); return 1
    log("staged_blobs_verified=all")
    p=subprocess.run(["git","commit","-m",MESSAGE],cwd=WT,capture_output=True,text=True)
    log(f"commit_exit={p.returncode}")
    log(p.stdout.strip())
    if p.returncode!=0:
        print(p.stderr.strip()); return p.returncode
    new_head=gitt(["rev-parse","HEAD"])
    committed=sorted(gitt(["show","--name-only","--format=","HEAD"]).split())
    if committed!=manifest:
        print(f"HOLD: committed != manifest\ncommitted={committed}"); return 1
    for rel in manifest:
        blob=git(["show",f"HEAD:{rel}"]).stdout
        if sha_bytes(blob)!=sha_file(rel):
            print(f"HOLD: committed blob != accepted working {rel} sha={sha_bytes(blob)}"); return 1
    log("committed_blobs_verified=all")
    tracked=git(["status","--porcelain=v1","--untracked-files=no"]).stdout.decode()
    full=git(["status","--porcelain=v1"]).stdout.decode()
    log(f"new_head={new_head}")
    log(f"committed_count={len(committed)}")
    log(f"tracked_porcelain={'CLEAN' if tracked.strip()=='' else tracked!r}")
    log(f"full_porcelain_lines={len([ln for ln in full.splitlines() if ln.strip()])}")
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step66.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
