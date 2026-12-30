#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 33 only (after ACT closure write).
Narrow explicit manifest: status + plan-step33-boundary + boundary/freeze
checkpoint logs + accepted step33 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/
host-completed/host-fault/host-cancel/host-race/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipts and preserved
sensitivity snapshots, packets/receipts, accepted CHECK verdict,
independence, retrospective ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libraceawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step33"
HEAD_BEFORE="fd42fd405389a8f172eee8d33a83ee6b0423d242"
MESSAGE="issue-104-105 Step 33: accepted success/cancel race across native ABI (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step33-boundary.md":"11531d6798c16f67d257a0dcb8424b8a60d3e9835a75f013ea4bacdc3799d4ba",
 f"{STEP_REL}/observation-step33.md":"ff30909513389df870f85c2eb20460f6da7cf726b99b93c4e63148d896c53f83",
 f"{STEP_REL}/do-report-step33.md":"197bc4026c5e2b2aca6071fda907bd326b06954f04e7fff8d5454ad073ee29a3",
 f"{STEP_REL}/compiler/kolt_race_native.py":"0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c":"0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/host/Program.cs":"750640f61915b296b0318524321fee406a5e3e8cd26ee7731ec443a51a644873",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/check-report-step33-accepted.md":"683661456db1d743cecbe13df59358771b8763f7d23f86e6bdd90bc9ecac30ef",
 f"{STEP_REL}/check-independence-actual-runs-step33.md":"adb0b5bcf8b65908f2a6ea46dacf15a8a7717caf358752749afcc51366977b52",
 f"{STEP_REL}/retrospective-step33.md":"4c480eb66bc1fdbd4bea5b4fbb0332b5770b56ee8a0e906f447d8995fa1a323b",
 f"{STEP_REL}/retrospective-step33-ready.md":"fa7d2fe52beebfd4afbf5c3ccf03b2a74ff0eb6222c406eeb56079b8e27693bf",
 f"{STEP_REL}/check-receipt-step33-ready.md":"87689c55e29d02b68ee37dcf510dc8c70278ee72389dec830f4524615999372c",
 f"{STEP_REL}/check-packet-step33-pending-attestation.md":"6e36509b9d3ce0fc6aa4df03d64610e027e34974f34715db140bd2c598467d5c",
 f"{STEP_REL}/logs/verify-step33.log":"d446efbad5e8a2618ad2af22099a5df02b98580e76d4b3c3bea22df5b8b33ff6",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step33.log":"e17b78aea74d04cdac1f538309d1f15260adc03bfa88dd99408afd73cf920794",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step33.log":"873f59bf529d774452aee321eea4b508dae0aa901e7233ece5aa55eb09a7148b",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libraceawait.so"}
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
    for m in ("ретроспектива готова к сохранению","record: `completed`","Outcome (шаг 33): ACCEPTED","retrospective-step33.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step33-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step33.log","external-checkpoint-copy-freeze-step33.log"):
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
