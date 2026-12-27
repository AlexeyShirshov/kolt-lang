#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 42 only (after ACT closure write).
Narrow explicit manifest: status + plan-step42-boundary + boundary/freeze
checkpoint logs + accepted step42 paths (observation/do-report final,
n1 snapshots, CHECK r1/accepted, independence, retrospective ready+pinned,
sources kernel/stamp/host/inspector, reproducible scripts incl.
corrective/ready builders, all text logs incl. endpoint proof and preserved
dev-failure logs, per-run text evidence events/anchors/clocks/run/decode
logs, packets/receipts of all rounds, canonical kernel.o). Excluded:
shared libraries (libgcprog.so in build and snapshot copies), snapshot
status duplicate and snapshot kernel.o copy, stamp.o/bitcode, dotnet build
caches (obj/bin/out trees, build/*-out incl. measured host-out), bulky
binary trace payloads runs/*/points.bin (82MB marks) and raw.nettrace,
__pycache__/core/secrets — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step42"
HEAD_BEFORE="8cc7b6dfe1a1123c13efe2c9a5d2a8970ca766fd"
MESSAGE="issue-104-105 Step 42: accepted forced-GC native progress series (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step42-boundary.md":"928d3f0ca77eaf76c87c7d5062d837918dab96d7af1abfd397d14b7a9ac3ff74",
 f"{STEP_REL}/observation-step42.md":"94059b5daa94f8b18aa948948eed5980bf1458dc3d3a1c0f3e184c972a7f1688",
 f"{STEP_REL}/do-report-step42.md":"cb089fc7e2f84e9809bea1b95bf7aa9f8c23e271193f3c7f46ec71d76163fcaa",
 f"{STEP_REL}/src/kernel.ll":"a3759598f7343ffd6ff8571ee3a8de896d73cb19114381ad3a134896f72bee4a",
 f"{STEP_REL}/src/stamp.c":"949a56846a6b16a5511749259c47d36d4605372cd12f2156ae3a661ec8e04263",
 f"{STEP_REL}/host/Program.cs":"587539bd521916fbb242981f861aa26d85222e7f5e1772d6b62a1e949ac5492d",
 f"{STEP_REL}/build/kernel.o":"ce6644b626eaabf2cf2eda5af179efe664b46c66b40ffacf198448d58040bfab",
 f"{STEP_REL}/check-report-step42-r1.md":"790393b6aad06613eed180cb25ba413ce7e806d5981165c9f76694ab32fd5c0f",
 f"{STEP_REL}/step42-iteration-bound-endpoints-observation.md":"bb518d41a48311d04630f62366b6ecd7e34b6b545768aae58221c5d99432fb30",
 f"{STEP_REL}/check-report-step42-accepted.md":"b7368880f9371c7d05214435b5398d947417719b94ab58dea7acb33502171eaf",
 f"{STEP_REL}/check-independence-actual-runs-step42.md":"0cd425a515b3cb259f04f96d882a5fda46854057db1468928bffbf9ce3357483",
 f"{STEP_REL}/retrospective-step42.md":"39fd2472c6f85cfa8207d0335a3e31e12d749db3bc74720feac7953966ced8da",
 f"{STEP_REL}/retrospective-step42-ready.md":"f3871a8b2eedc0259d1168e1f073f96eaae241a37a216ac1dbaab8146d485851",
 f"{STEP_REL}/check-receipt-step42-ready.md":"94df614dadbf02ea1cc4661f7f4eabc3a4b51f5be26cdef9825a2f117015c685",
 f"{STEP_REL}/check-receipt-step42-recheck-n2-ready.md":"95acbc9a30eace3045fc536d9357d910138211b4ac627f90fff4db840ae52b3f",
 f"{STEP_REL}/check-packet-step42-pending-attestation.md":"85c590152a1eaa316367659447703f460d78d48afd5761782fcb133e939487dc",
 f"{STEP_REL}/check-packet-step42-n2-pending-attestation.md":"891ef7b32ea68adcdf3345f84d9fa0f367d2d0528b22bcf70d3295f3868f931a",
 f"{STEP_REL}/logs/verify-step42.log":"286825b012f2b8fdc88ea7dd152d27dc17039e818779dd75ae04221ac7504821",
 f"{STEP_REL}/logs/verify-step42-n2.log":"02e34c1938eaaf5e5580c17d65bd15c756d939bb2fdb114cca6f68944ba12cc2",
 f"{STEP_REL}/logs/endpoint-proof-step42.csv":"7658750e1389222db5cc884c74b5f088ff0bd27fdc81a8d683b0aebe48dc17d9",
 f"{STEP_REL}/logs/analysis42-corrected-summary.log":"eec853e8ff1bc776491a4199b8da0a90e0f4b67683aafc21853a7e6b740a2d44",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step42.log":"c77b3740dfaa92f89450ad34b697db271b035694cc45b7dd4fd5e30d6df7f7a2",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step42.log":"04e1bf6d5ea860ca1b6b815f0f919ea412161965ba7972cfe05f5ade3f2c091e",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step42-n2.log":"c1920125dc85c1b425dde511034d4fbc17ae9a9e2ef31d1bf7bbf953535cae5c",
 f"{STEP_REL}/n1-snapshots/manifest.log":"2cdcff8625f0c18aebcad938ff1d1a888a8bf5bdd0036cde67891b7defcc06db",
}
EXCLUDE_NAMES={"libgcprog.so","build__libgcprog.so","build__kernel.o","kernel.opt.bc","stamp.o","status-n1-frozen.md","points.bin","raw.nettrace"}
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
    for m in ("ретроспектива завершена","record: completed","Outcome (шаг 42): ACCEPTED","retrospective-step42.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step42-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step42.log"}
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","obj","bin","out","build") and not d.endswith("-out")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full): excluded.add(rel); continue
            if fn in EXCLUDE_NAMES: excluded.add(rel); continue
            manifest.add(rel)
    manifest.add(f"{STEP_REL}/build/kernel.o")
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_obj=rel.endswith(".o")
        if data[:4]==b"\x7fELF" and not is_obj: print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")): print(f"HOLD: binary object in manifest: {rel}"); return 1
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
