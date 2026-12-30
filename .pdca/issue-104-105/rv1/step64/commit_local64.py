#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 64 only (after ACT closure write).
Narrow explicit manifest: status + plan-step64-boundary + boundary/freeze
checkpoint logs + accepted step64 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Steps 31/61/62/63, fixtures byte-identical to Step 63 (no new fixture),
host/fault-host/completed-host/inline-host/inspector sources with
faultmig mode, canonical migrationawait IR/object + capability +
metadata descriptor, reproducible scripts, text logs incl. first-failed).
Excluded: shared libraries (libfaultawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step64.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step64"
HEAD_BEFORE="0567c7bfa53c7b0b77fa7fc794ef4684ecd3c816"
MESSAGE="issue-104-105 Step 64: accepted fault-path migration slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step64-boundary.md": "f5781a50372afa82428e30e20e4ce61cbcc7acfc91fc3e418bca9611511971d2",
 f"{STEP_REL}/observation-step64.md": "db707fb1107397a23869e2ee8a545f03cae0dcb5720162a47d315b21ac3c38fc",
 f"{STEP_REL}/do-report-step64.md": "fe3391f013b5b8c36bdcbab5a94cfeb1df2c4eafd2f3541271e05e3d1a8885d4",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
 f"{STEP_REL}/bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
 f"{STEP_REL}/fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
 f"{STEP_REL}/fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
 f"{STEP_REL}/host/Program.cs": "924626a8dbf5b08278b10066238843154ec131a1a5b9bf811a31720d56116ff5",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "0f2e3af56d20b746517f41bd931349c459da398ce2aa5a8d7dc574e4e44f98aa",
 f"{STEP_REL}/build/migrationawait.o": "da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000",
 f"{STEP_REL}/build/faultawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step64-accepted.md": "deedd306855cfe82325614e60d9dadf3402b78c1fd7f6cf3fe740f14173dca6a",
 f"{STEP_REL}/check-independence-actual-runs-step64.md": "253ceb212fbfb39ec47c9cbf9a9e9595929fd8922bbecaa38d527b6d5745e5b7",
 f"{STEP_REL}/retrospective-step64.md": "50f2ad6c2d84b93f00747fca7ccb9829d33fa53ea15caff60265715577420155",
 f"{STEP_REL}/retrospective-step64-ready.md": "27bf352151b778b246fb66ba8ebff00811b32f253d7364b4e2199ed7cdb5a06b",
 f"{STEP_REL}/check-receipt-step64-ready.md": "e8dac6965dc0c2270ec05ba86d023602c280be0d3df726ba6cff76e3643ce578",
 f"{STEP_REL}/check-packet-step64-pending-attestation.md": "9e8bd8aaf2e27660eb36cc860421f5f442a759ea34bcc9816a81331b693fb14d",
 f"{STEP_REL}/logs/verify-step64.log": "46caa72c7684fe06a044394192242559ca0e220f22e692a8cbdc93896d66564d",
 f"{STEP_REL}/logs/compat-step64.log": "f4e2635c84eb44db0becbac8580fa4f6fd302aa4a3abe602de666e57b6b0de57",
 f"{STEP_REL}/logs/task-start-compat-step64.log": "4cc44ee747963adc9ff76db0c55edfa16b177db3df505c223a3e653a7940dd17",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step64.log": "114901818f71b25a457c5e83d31e5a30452d68f3dcbb09b58a7fc62c5f9a3b74",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step64.log": "e3045af68297d4483324ee4898e566c8fbda6103ab1784303a1d636156f4eb58",
}
EXCLUDE_EXT=(".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")
BUILD_EXTRAS=["build/migrationawait.o","build/migrationawait.ll","build/migrationawait-lowered.ll","build/faultawait-capability.json","build/metadata-descriptor.json"]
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
    for m in ("ретроспектива готова к записи в ## Lessons learned","`record: completed`","Outcome (шаг 64): ACCEPTED","retrospective-step64.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step64-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step64.log"}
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
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step64.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
