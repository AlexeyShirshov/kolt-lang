#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 61 only (after ACT closure write).
Narrow explicit manifest: status + plan-step61-boundary + boundary/freeze
checkpoint logs + accepted step61 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Step 31, fixture-faultdiag/host/inspector sources with faultdiag mode and
protected Message read, canonical migrationawait IR/object + capability +
metadata descriptor, reproducible scripts, text logs incl. first-failed).
Excluded: shared libraries (libfaultawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step61.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step61"
HEAD_BEFORE="0581d61c0bc48ada74bfc9733b536a8ae54c5013"
MESSAGE="issue-104-105 Step 61: accepted async-diagnostic-failure slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step61-boundary.md": "455b4ed93e37a1dbf68c9e7083eecc035208104313cfa0b5944df6c736169214",
 f"{STEP_REL}/observation-step61.md": "e57213bb52ad3ecf1e4347c2a9ea593666d0edfd14deb3af17872638f7da5379",
 f"{STEP_REL}/do-report-step61.md": "e7cd81fffd470ea7b349388fb906e1b9addcbb173df6c95c29e9f47d30e3529f",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
 f"{STEP_REL}/bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
 f"{STEP_REL}/fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
 f"{STEP_REL}/host/Program.cs": "76fe3328f5b45cd0f9b302f86a16f6eefddd893f05fce53546ee34c313fed93d",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "5ac5423704755de9cacf58b8bb6e3459d1a049b0eeb47fb4595fcb0130d1ae0c",
 f"{STEP_REL}/build/migrationawait.o": "da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000",
 f"{STEP_REL}/build/faultawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step61-accepted.md": "624c8ff6691cf660bb649fec03b436500361714f585d3b424dc951a870aa8137",
 f"{STEP_REL}/check-independence-actual-runs-step61.md": "fe9829fcd7ebbd366a38c60dbac38a2e123426153a89cc4b9022b98c3bfa2348",
 f"{STEP_REL}/retrospective-step61.md": "71b8d9070085df4d030a3b544aa0ab9a4bd29a833d5f8ed91913e53210827743",
 f"{STEP_REL}/retrospective-step61-ready.md": "90c5986420f59607d3c8f968a1b839fa5139a14ec723bdcf11b746cc661affc6",
 f"{STEP_REL}/check-receipt-step61-ready.md": "26f121d7ec1931139db200df8b051286a1d8536d329d459f1c5a2e49383ce568",
 f"{STEP_REL}/check-packet-step61-pending-attestation.md": "900138852e12c369330178df1078377edd0750d33324a81ea71d9c043cdf2840",
 f"{STEP_REL}/logs/verify-step61.log": "08506f1c254020124862a6a50f491bd147d30a08701e24426977d3a944dac1f8",
 f"{STEP_REL}/logs/compat-step61.log": "67176ad644979d1b0c2d08f39d63c82e242c0eaee08e9cf4c4eaab4aaa662522",
 f"{STEP_REL}/logs/task-start-compat-step61.log": "c594222532678b823f1960c00297051d99ad67d236d85089532c894d72ba0d53",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step61.log": "620a7eef8befeb1488f72ce588c72f3b12ece6205aad6bc03f5f38b864cf22e0",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step61.log": "b8b15739e2420788da988df4c3c9a0cf121970e4fb3d3611ee68ace8590b3c14",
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
    for m in ("ретроспектива шага 61 завершена","`record: completed`","Outcome (шаг 61): ACCEPTED","retrospective-step61.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step61-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step61.log"}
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
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step61.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
