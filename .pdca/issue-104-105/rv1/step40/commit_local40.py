#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 40 only (after ACT closure write).
Narrow explicit manifest: status + plan-step40-boundary + boundary/
freeze checkpoint logs + accepted step40 paths (observation/do-report
final, n1 snapshots, CHECK r1+accepted, independence, retrospective
ready+pinned, successor compiler, bridge, loader host, fixture,
inspector, .kolt samples, generated managed sources, generated IR/
objects/descriptor/capability, reproducible scripts incl. corrective/
freeze/ready builders, all run logs incl. preserved dev-failure logs,
packets/receipts of all attempts). Excluded: shared libraries
(libmixedsync.so in build and snapshot copies), snapshot duplicate
DLLs, dotnet build caches (obj/bin/out trees, build/*-out),
__pycache__/core/secrets — reproducible sources/scripts/logs/IR/objects
persist. Canonical .o objects included deliberately; other ELF rejected.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step40"
HEAD_BEFORE="df7a33ec421ab4e999a5d5b9a81466f342266e24"
MESSAGE="issue-104-105 Step 40: accepted mixed synchronous chain (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step40-boundary.md":"a4031e147c4c5ec7e850cc1e8c214cc670852c266ff270d2ea8ec9d0145c6cca",
 f"{STEP_REL}/observation-step40.md":"18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1",
 f"{STEP_REL}/do-report-step40.md":"1306533bc6c2fe098071571fec200c18974fc1e7d3cf7b53b5d0502ca1db5729",
 f"{STEP_REL}/compiler/kolt_mixed_native2.py":"96fd24b2b1a7e6284ceab3cc602e4d95012945c358506ffc6962bdd37fa1fc69",
 f"{STEP_REL}/build/generated/ManagedCaller.cs":"364008d964dbd543f84de380cd64fbe3fd01b6e3fe0fd6ae8f0d3605db33f35c",
 f"{STEP_REL}/build/generated/MixedGenerated.csproj":"fcd04bea517ec19a60973fed5e15aa78d132e747c42d3974bffeaaba443867d3",
 f"{STEP_REL}/bridge/bridge.c":"4580f1c26a462129db84bca7dbcbde01972d5492313e51616465a5ff37fdbcea",
 f"{STEP_REL}/host/Program.cs":"86527959c4c4814a05c033b65c36fb7fc1527dd68b3719fa55b297abbc83c701",
 f"{STEP_REL}/fixture/SyncProbe.cs":"8ab9ff16b2a6b3e49680bcc5e1d3be9cd1568743c8248e3c9da846eb720a76d5",
 f"{STEP_REL}/samples/mixedsync.kolt":"cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
 f"{STEP_REL}/build/mixedsync.ll":"fb852305db7b3995d0707851346f5f62be1db12445df2466fdde01b7d2599aa7",
 f"{STEP_REL}/check-report-step40-r1.md":"3316eafea90f6a3f95817e34622587b699fc40c6cffd603116153a3d8272fd15",
 f"{STEP_REL}/check-report-step40-accepted.md":"a7bd8d16cf8b1df5a7c19337c964cc2e22160f4ef423ba15cb488666eee81b54",
 f"{STEP_REL}/check-independence-actual-runs-step40.md":"22c885506385f64222d1b22bcbf729154b3e1af44b9c5962ed954c1436dc9a2f",
 f"{STEP_REL}/retrospective-step40.md":"8ce6de6f9cd5e43ee2ebb3e21db2d30d28b58c8543e5c9c4bd50a08e584603a3",
 f"{STEP_REL}/retrospective-step40-ready.md":"659a14e394fb5860f28984f6c4f0c4d2d0d453d6213c554444c3580278116c1a",
 f"{STEP_REL}/check-receipt-step40-recheck-n2-ready.md":"93bf636d12a0659a1ec57116ae40090c7c3d77699b62ce3cd36a75d5cfffd5aa",
 f"{STEP_REL}/check-packet-step40-n2-pending-attestation.md":"ec4b504e5c7f6c0d6341fc5c7af01ac16ae214137d856d28ba7dd992ddfd6efe",
 f"{STEP_REL}/logs/verify-step40.log":"2926c47b45356bd2511bbfb259f70f09e9598b4e982f72083bf58af9ab4bd565",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step40.log":"db6f2fdbf6e978f9d9f99c625dac2d7e707a2974e91cf722c76c3a579c460535",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step40.log":"0dcbad09bfc78f1cabc13551ea23e17602db7e1fc1a1a3ef4d154f58713c8ebd",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step40-n2.log":"46a4981414ea59e6fa583dc20b59169b51ae9cd4660c88a429f642d13ae75375",
 f"{STEP_REL}/n1-snapshots/manifest.log":"020bc7f08726a1e5975bcb416a142a9b55205c901244c3ab6f669c05856dc385",
}
EXCLUDE_NAMES={"libmixedsync.so","build__libmixedsync.so","build__host-out__MixedHost.dll","build__fixture-out__InteropProbe.dll"}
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
    for m in ("retrospective complete","record: `completed`","Outcome (шаг 40): ACCEPTED","retrospective-step40.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step40-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step40.log"}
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
