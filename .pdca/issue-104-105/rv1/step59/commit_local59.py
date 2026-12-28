#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 59 only (after ACT closure write).
Narrow explicit manifest: status + plan-step59-boundary + boundary/freeze
checkpoint logs (n=1/n=2/round1) + accepted step59 paths (observations/
do-reports n=1+n=2, CHECK reports r1/recheck/accepted, independence,
retrospective pinned+ready, packets/receipts n=1/n=2/round1, Kolt sample+
probes, compiler/bridge byte-identical to Step 36, fixture/host/inspector
sources with deferred-release fix, canonical migrationawait IR/object +
capability + metadata descriptor, reproducible scripts incl.
corrective/evidence runners, text logs incl. corrected + preserved n=1
traces, n1-snapshots, evidence-round1, first-failed).
Excluded: shared libraries (libownawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step59.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step59"
HEAD_BEFORE="3213a1e1f9ebca838cc5398a1ec4518bf9353486"
MESSAGE="issue-104-105 Step 59: accepted GC-overlap slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step59-boundary.md": "00292e88432df9afbdc116bc0344e2de1c2f29c779309a761c68e9f98dcd9611",
 f"{STEP_REL}/observation-step59.md": "ca5f437ec489975e0e1418ba2e3696dcb93587b83112b70310a22973e04c19ae",
 f"{STEP_REL}/observation-step59-n2.md": "6ba665b5dd837e1f1a8c52f4005080dbea4a23f8bcbe8dffc82fadbc18d41b30",
 f"{STEP_REL}/do-report-step59.md": "f609c17c69547b5a8d5290ca332dbe0b309159dc39514dacde7d8b8378c52513",
 f"{STEP_REL}/do-report-step59-n2.md": "edd099e2e279dfe1f0906232096040d9d7138bc0d44a622879643a710929af1b",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_own_native.py": "7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d",
 f"{STEP_REL}/bridge/bridge.c": "b855b9cdf54491d6cdd57aad9a4373ede57f232c300fee7ef6437715158d7490",
 f"{STEP_REL}/fixture-cancel/Reader.cs": "c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/host/Program.cs": "4fcf8ba92f815108969de4cba4daa1cec89c4b6092373bebf1b7fc1f460f1226",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "541373ca68081fa77e2a4985bbb9e5cba7c49c675a1b7f68357c6311e5f5e31b",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "f8d9de0964d061ba23b172094de1949e21e292091676dfed3ac376c7a1146a82",
 f"{STEP_REL}/build/migrationawait.o": "a7713509966da50d3cd49cda96b06609c93100754ab8203fa39c595393dcd0f9",
 f"{STEP_REL}/build/ownawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step59-r1.md": "030fe59a68866edde53e4f31919bf0d4b7d1cd940583dafcd74648ef09b4a8b1",
 f"{STEP_REL}/check-report-step59-n2-recheck.md": "187fe538a1d791bd4a8ca000afdf9379daf9b5bf66db7b4ce8732e760f06ab2a",
 f"{STEP_REL}/check-report-step59-accepted.md": "81e0948b0d3163af989e36fa9763ae158060fba495492a2a32c4473732ea4828",
 f"{STEP_REL}/check-independence-actual-runs-step59.md": "60abdb704c1d962ee6d4e7b01930a5b52cf22e3a0e9b99f4c687ae4baec2d2c7",
 f"{STEP_REL}/retrospective-step59.md": "8e49d3cd384b8d9da4b820557bb7ce09ec1ccd502251c74c48105cff71937b59",
 f"{STEP_REL}/retrospective-step59-ready.md": "7bda1230defe8aec2f02b142f6bae3612b5186407fab2c4d93b64ae579b0ff02",
 f"{STEP_REL}/check-receipt-step59-ready.md": "b8654604cb369db1b4027e032263bb4b24671bcb37782125aff1a74cb4a7e55f",
 f"{STEP_REL}/check-receipt-step59-corrective-recheck-ready.md": "b82fd70c56d59d4b925dc3d674107e474c8cb9086d1a0b59c607e9179773014e",
 f"{STEP_REL}/check-receipt-step59-evidence-round1-recheck-ready.md": "dcb37d4c1e7f2e1a96e9611c615330568e8c6f522bd45abd0dc8a533e62d5142",
 f"{STEP_REL}/check-packet-step59-pending-attestation.md": "cdf306b54d77465ff1a5a333de7b0ded3f70b895553ad8c273cb777c5435bc8a",
 f"{STEP_REL}/check-packet-step59-n2-pending-attestation.md": "3cb765b60a2013fd39eb5a856840f922ebd2d16bb150db055b4f0ed8ffdc47ab",
 f"{STEP_REL}/evidence-round1/evidence-report-step59-round1.md": "26ed088155ceb34c259a04b37a7a0c8395f92fe4ab92a024b9250e428357d8fa",
 f"{STEP_REL}/logs/verify-step59.log": "506e15881bcbb68ccf02de958f5d5c22fdaf37742954786b715dd782c12579ad",
 f"{STEP_REL}/logs/compat-step59.log": "9dfe820d6f9b0b334b088b932813563588c0c3cc93fd37e6866c7d3eb8a6a5cb",
 f"{STEP_REL}/logs/task-start-compat-step59.log": "ec629d5087da0df1711bb00cbb271c5fe866f3d3d152bf7c0d90f5b192fd829c",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step59.log": "2c39eec8b3d0fd61e4bf51d29ba039ffa1cca09789e8b9dc0c4d1aaeefd5ac39",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step59.log": "10b350e232fc767fa7b00c3ca43520fc2cb97a00e875f93f34ff31e9794fc5c4",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step59-n2.log": "b92a2cc2cfac95fadb309de5ba2a6724d3ed22e132d73700d03f23b494bad653",
 f"{STEP_REL}/evidence-round1/logs/external-checkpoint-copy-freeze-step59-round1.log": "ad45ccda504854a62131cf567d6a5f6ff2e7a52bb06a618885e63127d91b0b9d",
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
    for m in ("ретроспектива завершена","`record: completed`","Outcome (шаг 59): ACCEPTED","retrospective-step59.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step59-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step59.log"}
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
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step59.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
