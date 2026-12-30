#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 67 only (after ACT closure write).
Narrow explicit manifest: status + plan-step67-boundary + boundary/freeze
checkpoint logs + accepted step67 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Step 32/65/66, fixtures incl. new fixture-cancelinline, host/cancel-host/
cancelinline-host/fault-host/completed-host/inspector sources with
cancelinline mode, canonical migrationawait IR/object + capability +
metadata descriptor, reproducible scripts, text logs incl. first-failed*).
Excluded: shared libraries (libcancelawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step67.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step67"
HEAD_BEFORE="fe57954d0e035feb68ee924eb078132fcbfe22a4"
MESSAGE="issue-104-105 Step 67: accepted inline-cancel slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step67-boundary.md": "e797c37079a9b81188922d3354e7d0883feff06a75d19da8b531fb80ec77f93c",
 f"{STEP_REL}/observation-step67.md": "5dc28255de9765496c4bdcc70cc45d20c795ae063286e866d5ed70b1cca8be75",
 f"{STEP_REL}/do-report-step67.md": "b9efa8cef420f634d9f70d50b1f15de00579c946d597d12e6ee36c184b260860",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_cancel_native.py": "0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c": "0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-cancelinline/Reader.cs": "b25f04a3e8189fddf02a9db529824e9bb2144b476f2c489046bce61c8536880f",
 f"{STEP_REL}/fixture-fault/Reader.cs": "102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/host/Program.cs": "21f900dfe6a038b0994f233494d9e2066dfd25e5262f9d41ec266054229cdf30",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "555425a1e9c29b7e973647aba3b75b58c9340ea452fc8ad49a3c9f7b48dbb48b",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "557bd181922293845ac836ecb3455a384e7f806f43d1c4b2f45c33fdd44e9007",
 f"{STEP_REL}/build/migrationawait.o": "9db43977dfaf8ebd5134e101e966b760d2fed792491f322ac87b33b85bc3b3fc",
 f"{STEP_REL}/build/cancelawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step67-accepted.md": "3be52a3c199d9c08c58d4a714a3e03c146144732a36614b9b0bb21bdae1eb57b",
 f"{STEP_REL}/check-independence-actual-runs-step67.md": "a039484082ab87611935cc8911de2657b6595e66924740d00d6971290af3daad",
 f"{STEP_REL}/retrospective-step67.md": "7a0b5648bd36c3d36670ecc50f05cd69b5bf8444051144029ca32e303058e7b7",
 f"{STEP_REL}/retrospective-step67-ready.md": "aa27e69e9f4719a59c81e2d9c465a3f50a3cb9465c025b8c2571bf55a652c3b6",
 f"{STEP_REL}/check-receipt-step67-ready.md": "1d131545476a9edd92405c8fdfd46a46f42ff9eeb8ea5e11f4d0f18a21307bba",
 f"{STEP_REL}/check-packet-step67-pending-attestation.md": "321b679ee7204779555897a5c06d60b94028732f9511c9a965c187b91a9be3de",
 f"{STEP_REL}/logs/verify-step67.log": "b6750a8c70a5b42b12ada0f2c5f18a161f929c26dca78a20c79342e9c2f7f947",
 f"{STEP_REL}/logs/compat-step67.log": "bc8bc1a2918cee796ce23a3832b2f8b506f64ef0bff63facf011f01ed7ef3f72",
 f"{STEP_REL}/logs/task-start-compat-step67.log": "cddf5f21d00f2ce7a32d7aea219fcb322f25a012025434e51f7f66577087f17b",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step67.log": "b1f60e21ea54c2037cc84e24e1084b992420613334dffed815763108137c5f82",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step67.log": "315ba57fbbe15d3940d5507c20467cd34e93c16df335a3d886c066c2c95ea258",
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
    for m in ("ретроспектива шага 67 завершена","`record: completed`","Outcome (шаг 67): ACCEPTED","retrospective-step67.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step67-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step67.log"}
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
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step67.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
