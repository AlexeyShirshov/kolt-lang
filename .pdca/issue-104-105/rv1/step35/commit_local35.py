#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 35 only (after ACT closure write).
Narrow explicit manifest: status + plan-step35-boundary + boundary/freeze
checkpoint logs + accepted step35 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-fault/fixture-cancel/fixture-race/host/
host-completed/host-fault/host-cancel/host-race/inspector sources,
canonical generated IR/objects/descriptor/capability, reproducible
scripts, all run logs incl. regression receipts, preserved dev-failure
logs and sensitivity snapshots, packets/receipts, accepted CHECK verdict,
independence, retrospective ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libgcawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step35"
HEAD_BEFORE="7c78b9c5a703f4a3d5f78c98ae7d8a3618c4991a"
MESSAGE="issue-104-105 Step 35: accepted forced GC lifetime during pending await (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step35-boundary.md":"217541f0c4fc9c678fe7856336b2efff910eac51095f468c27702b824da723e8",
 f"{STEP_REL}/observation-step35.md":"62ff445c5754751d68317855f22c729da25f1ea3488653d4dbe69dff3c8ed9a7",
 f"{STEP_REL}/do-report-step35.md":"d1d93d819d0805ceb849725eb4ba111d347869165e4684f7e8d4af8d32fd4e21",
 f"{STEP_REL}/compiler/kolt_gc_native.py":"0fafaa4d6f127b64cb7d0f2aa8dcf1f8f327931ba2aa500bb5752e59d131f232",
 f"{STEP_REL}/bridge/bridge.c":"0cca1b9f7d6ff65d2bb4b4eca840045e5449527d8632388ad971e60100f33101",
 f"{STEP_REL}/host/Program.cs":"b240f70a41e69069dce941e175b57e5a0d3f54889cabac609ec7b397dfc30082",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-fault/Reader.cs":"102af8c1b55051302785048f970ef841f0a91b42c9245de380a2975e3caa4289",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/fixture-race/Reader.cs":"ef56cd0a4456fdc3425364d6c20672d1682d2c408f77e44f62a04f2d69ba150f",
 f"{STEP_REL}/check-report-step35-accepted.md":"602be89cd4fa7463696841183ae5f03a3a08b511c2575ad8ea5277a41677e67a",
 f"{STEP_REL}/check-independence-actual-runs-step35.md":"e64f3ba2909c88a5125df2483e47673260997018fd31f15c174abf7f250a606b",
 f"{STEP_REL}/retrospective-step35.md":"a10b9d307feeb7caff752387753696171bf8ea7714173f9d23494ed35fbca93c",
 f"{STEP_REL}/retrospective-step35-ready.md":"75f8293a1785906289ce4e2485b659f964915e20a1d873bd40573368ca23e83f",
 f"{STEP_REL}/check-receipt-step35-ready.md":"1c8bb2b3c1d77e61e5a1b9c642c525e472eced4a8f2768e8cf16d0fd7afe8220",
 f"{STEP_REL}/check-packet-step35-pending-attestation.md":"2d98a1d6863e47b109d763ccfef5378dbf7965d16fc64038774891b27056facf",
 f"{STEP_REL}/logs/verify-step35.log":"8fb51bd922168581c269e4917c1ef001bea0e0218baa2fdecb3c9ade54be288b",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step35.log":"0d3da7544c785339cc7aab31f817cc73b7932ee6c653cf4b7bcee6696a349ddd",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step35.log":"ca20b90502b63b85a450a58cb6dddd1058226fac46e4f914ffa92efce0a172b2",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libgcawait.so"}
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
    for m in ("ретроспектива готова к сохранению","record: `completed`","Outcome (шаг 35): ACCEPTED","retrospective-step35.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step35-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step35.log","external-checkpoint-copy-freeze-step35.log"):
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
