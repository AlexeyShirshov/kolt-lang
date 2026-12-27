#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 32 only (after ACT closure write).
Narrow explicit manifest: status + plan-step32-boundary + boundary/freeze
checkpoint logs + accepted step32 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/host/host-completed/
host-fault/host-cancel/inspector sources, canonical generated
IR/objects/descriptor/capability, reproducible scripts, all run logs
incl. regression receipt and preserved sensitivity snapshots, packets/
receipts, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libcancelawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step32"
HEAD_BEFORE="531a2aa4e2dee710e9e758b7106fb40aabcd8e94"
MESSAGE="issue-104-105 Step 32: accepted cancelled Task across native ABI (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step32-boundary.md":"df09683732d95ecd4407b898089dc46482d45b4fbd1a14a8007369d74f379e93",
 f"{STEP_REL}/observation-step32.md":"fce278d48691f1b9d28662a9b1121c1ab112e18a7eacba185e03e7388aa87e8c",
 f"{STEP_REL}/do-report-step32.md":"8576432bdfcb6f4c8b6ea6c1332ce5f58d1cc0f450beabd26a6cbccc3292926a",
 f"{STEP_REL}/compiler/kolt_cancel_native.py":"0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c":"0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/host/Program.cs":"057431c84a4a9185304793270f59ff6d8e1bc67ee36c3f9942dfbd2e28c12ca9",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/check-report-step32-accepted.md":"f7068e607a0ca6ee0e2c9b3a5a9a12a01e9f6d26294668a30a2a2700ba378437",
 f"{STEP_REL}/check-independence-actual-runs-step32.md":"777568681f0ab0146eb0c2b654a0f7d9091fbe937f5b5a6f0862446ea64437d9",
 f"{STEP_REL}/retrospective-step32.md":"d3345c16f096e7297821a6158f32d433f79dd59cc6adea221411c3b219ba39e6",
 f"{STEP_REL}/retrospective-step32-ready.md":"98e02225884c6358951f96e0e9e3712f5116f223476270490c244510cf475c59",
 f"{STEP_REL}/check-receipt-step32-ready.md":"16730d8341857816e0c1cb517413b79e920deaef4eed7a886f7aeed2fc6c3ed9",
 f"{STEP_REL}/check-packet-step32-pending-attestation.md":"cb756bb884f281097b5297936840e8078e0b2bf5aa43429d17b99a8b01b995b3",
 f"{STEP_REL}/logs/verify-step32.log":"86bcaacc624839abe6b393f172c254e75056fce09961929ce772d538137f588e",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step32.log":"0bc88441aee35c251633ee8b4b2ccc09d5115096c968fad8f2725a5bb6a6a238",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step32.log":"c028714e67e0d8c4017a412a266c628a05d4ed264fce2e7fef81d755c6ec3727",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libcancelawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out","host-fault-out","fixture-fault-out","host-cancel-out","fixture-cancel-out"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 32): ACCEPTED","retrospective-step32.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step32-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step32.log","external-checkpoint-copy-freeze-step32.log"):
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
