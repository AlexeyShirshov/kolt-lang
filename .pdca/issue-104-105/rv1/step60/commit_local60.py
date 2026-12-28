#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 60 only (after ACT closure write).
Narrow explicit manifest: status + plan-step60-boundary + boundary/freeze
checkpoint logs + accepted step60 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Steps 36/59, fixture/host/inspector sources with gc-own-teardown mode,
canonical migrationawait IR/object + capability + metadata descriptor,
reproducible scripts, text logs incl. first-failed).
Excluded: shared libraries (libownawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step60.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step60"
HEAD_BEFORE="4d27e92b15f1a932bd9c0fc2305a406193eaf0d5"
MESSAGE="issue-104-105 Step 60: accepted teardown-wins-under-GC slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step60-boundary.md": "d0af36339a13e01ef2be718cd2705b7292e0ad390bc961fef120cd5cdb7cbcfb",
 f"{STEP_REL}/observation-step60.md": "ed495f32295b099659949322a7c4721da1623be663ddaeb0cd1aad5449db3681",
 f"{STEP_REL}/do-report-step60.md": "fc140f197981fc8103319853b831cce43b17f6058117d7f6ef5ce990d8d3a284",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_own_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/host/Program.cs": "b3d64666569a18d27d992dc4110ea8c10d8c4335b020c746d085875a48884831",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "bf9edeab6ad187a7140157ee6f4ef8eb3c8e28d890ec4ddefcc37133491b483e",
 f"{STEP_REL}/build/migrationawait.o": "a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9",
 f"{STEP_REL}/build/ownawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step60-accepted.md": "0c3d532a1c6dd3f9361c323fdd7c8419d63682290c17c494ac1a532c54b7c725",
 f"{STEP_REL}/check-independence-actual-runs-step60.md": "1885500a11143200bb2dcc972f2f675efaa41b9fc504b41f2ee5d82ad7273a1b",
 f"{STEP_REL}/retrospective-step60.md": "0d474d621d1d943f3ba1a5845542901e9f7e0eb977e4ae7184628eb8a1d14ff4",
 f"{STEP_REL}/retrospective-step60-ready.md": "6a5af5a2358463aea1e5cc13b623f7d7e2cc103ae49dc2f94bbd9fd850c8245f",
 f"{STEP_REL}/check-receipt-step60-ready.md": "2cec43be3ba1f5bc333e4466746bc62e1718e8940af225d305d1f7eb087e3d9a",
 f"{STEP_REL}/check-packet-step60-pending-attestation.md": "2b31f75a14497cbfcba459c835a5e1ca9e993ec6ec0eb3d0daf052acc8f41d72",
 f"{STEP_REL}/logs/verify-step60.log": "1fbe2932ec10b29fe7c37ed5b54de3a37cb23d92f8d82400d7bc422aa5ac4168",
 f"{STEP_REL}/logs/compat-step60.log": "f26f3576ffa7b5b46391181d834c9312fe90832267e803d483d031397698e320",
 f"{STEP_REL}/logs/task-start-compat-step60.log": "672bd97372d77434123384cc286f6e360a2ff73f1b05da396c61833dcf92ef25",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step60.log": "b353f39c91894adf27cc1effe8e35b4667be293021aee897fc8c1408aad287df",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step60.log": "884d4c9c6830342e0c6969691586539bdea0f07619e8c5fb72dd14ed6cc04176",
}
EXCLUDE_EXT=(".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")
BUILD_EXTRAS=["build/migrationawait.o","build/migrationawait.ll","build/migrationawait-lowered.ll","build/ownawait-capability.json","build/metadata-descriptor.json"]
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
    for m in ("ретроспектива готова к сохранению","`record: completed`","Outcome (шаг 60): ACCEPTED","retrospective-step60.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step60-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step60.log"}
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
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step60.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
