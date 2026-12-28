#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 39 only (after ACT closure write).
Narrow explicit manifest: status + plan-step39-boundary + boundary/
freeze checkpoint logs + accepted step39 paths (observation/do-report
final + n1/n2 snapshots, check reports r1/r2/r3+accepted, scout,
independence, retrospective ready+pinned, compiler, bridge, .kolt
samples, fixtures, canonical+sequential+probe hosts, inspector,
generated IR/objects/descriptor/capability, reproducible scripts incl.
corrective/freeze/ready builders, all run logs incl. round1/round1-n2/
round1-n3 evidence and preserved dev-failure logs, packets/receipts of
all attempts). Excluded: shared libraries librepeat.so (build and
snapshot copies), dotnet build caches (obj/bin/out trees, build/*-out),
__pycache__/core/secrets — reproducible sources/scripts/logs/IR/objects
persist. Canonical .o objects included deliberately; other ELF rejected.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No push/fetch/remote/tracking/publication, no tests, no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step39"
HEAD_BEFORE="d6c0b47909e047f61903e8e554a44ae569c56eae"
MESSAGE="issue-104-105 Step 39: accepted repeated pending cycles (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step39-boundary.md":"88f7baaeebbcb723f485c7a5bd228a7f0dc6779886f54784f52925bf59841254",
 f"{STEP_REL}/observation-step39.md":"e6356ebc40ab2c14504cceccd3f8a4ef8f9da263a3a954578f02f97d6155cbe0",
 f"{STEP_REL}/do-report-step39.md":"54700ea36039a7d9397a8134ff31924365d341c89d7e052ecdb94cb167efee0e",
 f"{STEP_REL}/compiler/kolt_repeat_native.py":"a1477e108e33c9d0de6dd80aa26a8ccb8efc2de8bff705c1e77225d78c5ae504",
 f"{STEP_REL}/bridge/bridge.c":"b3cd3118effbd703507ced2f7828c17d5791eda85320e0a30521a1e64f2da383",
 f"{STEP_REL}/host/Program.cs":"00eb8e60710873ebbd747bd0939c90445b962b02e89c4bd7d6f4ae8f40072ea0",
 f"{STEP_REL}/host-sequential/Program.cs":"2fcd6e2bfaefa0e4560d71f761f96107a9789bf5b81e1229c3ce574e18618e23",
 f"{STEP_REL}/round1-probehost/Program.cs":"f1374a60eeaaaad92bfa7fd5571974ac429549b57fd4255143569eb3e8e83eea",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-cancel/Reader.cs":"c8514fb588efe8801c4eaa3641896ae9793ace711a3b6fcc87eadfd48b19deb5",
 f"{STEP_REL}/check-report-step39-accepted.md":"8f9d6d454384467c6e4181a76f7b4ddfbefa4488a8c9b15a45c47dacf0e15124",
 f"{STEP_REL}/check-independence-actual-runs-step39.md":"003118ae38a6cad8a8ba2b12236713612705233f1c212f21282f3533e1196577",
 f"{STEP_REL}/retrospective-step39.md":"1d15509951d4f268f7ae465805e4684391df068188127648eda8a74a56467b15",
 f"{STEP_REL}/retrospective-step39-ready.md":"802810b376be216c424ae081e0aeb2c89c24d72aaa57c2c95a199b00d35e4ba8",
 f"{STEP_REL}/check-receipt-step39-final-recheck-ready.md":"8dd07176194e8e529b2eeedd2f5e5a2731c4539c8e3230ce071c3a40bd7cff4c",
 f"{STEP_REL}/check-packet-step39-pending-attestation-n2.md":"0195840cae10d77a2c0e810454ebd65e9b008a98c2b6a6c69ed7819477b9866d",
 f"{STEP_REL}/logs/verify-step39.log":"0a7f17799cabbca495e0ad6654f89067816e67f186fafa21649c7e598c27abfc",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step39.log":"8ec10c4c8ae2ba948f536531cd33dfbfe8d9385f552fac3ebbe5163c774f3050",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step39.log":"725d3043021ad63cf60319b1580897781ce0ddc672d76c6e1ac9c60b15eacc34",
 f"{STEP_REL}/logs/external-checkpoint-copy-round1-step39.log":"800a1eb827a7f9221dd2f1d3566387fa75bdf0610bd1243b283e7c1a40ffe0b9",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step39-n2.log":"904c77630759f23fd88011435fd544bcbfe728c3dfec18f1cab8161de6c21151",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step39-n3.log":"a90ce50b212925b8aeec9a5bcc405feb2a3f0a0a0034d4451b84fe382a710127",
}
EXCLUDE_NAMES={"librepeat.so","build__librepeat.so","commit39-stdout.log"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 39): ACCEPTED","retrospective-step39.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step39-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step39.log"}
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","obj","bin","out") and not d.endswith("-out")]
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
        if "__pycache__" in rel or "/obj/" in rel: print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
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
