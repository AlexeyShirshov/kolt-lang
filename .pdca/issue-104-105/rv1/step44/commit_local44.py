#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 44 only (after ACT closure write).
Narrow explicit manifest: status + plan-step44-boundary + boundary/freeze/
round1 checkpoint logs + accepted step44 paths (observation/do-report final,
CHECK r1+accepted, scout, round1 observation, independence, retrospective
ready+pinned, kernel/empty/control/calibrate + host/inspector/calibrator
sources, canonical build/kernel.o, reproducible scripts, all text logs incl.
preserved first-failed calibrations and callerloop inspection logs,
packets/receipts of all rounds). Excluded: shared libraries
(libsyncbase44.so), build executables/caches (build/*-out, obj/bin/out trees,
build/control+calibrate executables, kernel.opt.bc), __pycache__/core/
secrets — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step44"
HEAD_BEFORE="2977177ad358008b5e2314969513d8b53ce834cb"
MESSAGE="issue-104-105 Step 44: accepted separate transition overhead (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step44-boundary.md":"05392a891dd36113d6e50aa88fc1a56dca487027b2ef36220fc132eaec070839",
 f"{STEP_REL}/observation-step44.md":"7055b7a943ff743a5087fbdcdf00ef23a56868b17d150c8cbf9ea71308771d2d",
 f"{STEP_REL}/do-report-step44.md":"fc4ed4ef335daf5eea65d2beb984a3a6ca2abeccc80342953ab17011d649be0a",
 f"{STEP_REL}/src/kernel.ll":"37cf1aa15ec6243f66b0a46eb7733d5bdd009f094f01ffff7991ba1c9af037b9",
 f"{STEP_REL}/src/empty.c":"58f2d2977abb226fb61611afda513b13285c1b54a6e1459a05b0183341690d8d",
 f"{STEP_REL}/src/control.c":"7117eddb062a1af819dae8956d9208f541de6ceb1c4bbf933e1d2b445210932d",
 f"{STEP_REL}/host/Program.cs":"028c234b4626610a3409bad45ed52ed480d3a71534c9e08569ad7b555bece735",
 f"{STEP_REL}/build/kernel.o":"fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92",
 f"{STEP_REL}/check-report-step44-r1.md":"f9ea7171397a777eeb93be26b13dd7bee164bf5cf4d374f499b54de407fc09ea",
 f"{STEP_REL}/check-report-step44-accepted.md":"7a315a2db11e8fdecf5aaaae938288ee10f129656ff391e283a45e4a3a767eeb",
 f"{STEP_REL}/check-independence-actual-runs-step44.md":"d67159834772592a9cb6acae00bfeea6b5a1a0affba8d9381003021f9992d6fb",
 f"{STEP_REL}/retrospective-step44.md":"a3085c8d6c5288d1df455d53bf1d1d57039401611e78239af1c5b17d8e5f8dff",
 f"{STEP_REL}/retrospective-step44-ready.md":"e2baafa7f964901d1464bd1d019a077faf69678c8c32173f25bbad393a812463",
 f"{STEP_REL}/check-receipt-step44-ready.md":"c75ea08a30fb89c3f497cc69470cf28fe0f96a88e72b472b58a3443f176d434d",
 f"{STEP_REL}/check-packet-step44-pending-attestation.md":"a766e39b85696162f475ec670eea4445815f1bcd8c852138d6179297f1ccbfd7",
 f"{STEP_REL}/check-packet-step44-round1-pending-attestation.md":"3ce55d8e829dfec7a71fc337cad387942d361fadbc4e520da6787668eb2aa843",
 f"{STEP_REL}/check-receipt-step44-recheck-round1-ready.md":"3e7faf4a0b112130a45a1d2142219fa6353e367d559725f6bdc88b666bc4372e",
 f"{STEP_REL}/logs/verify-step44.log":"d7857cb6e21fff4538c558256eefd78a4261978245a2670569085780d01fd037",
 f"{STEP_REL}/logs/analysis44.json":"f516de2d3025c094899c1fa324077fdf496c6e64cc42efbfc8ec64219eefcf09",
 f"{STEP_REL}/logs/compat-step44.log":"0b4f291aaaae8170fd136b7b94661906d27ff5019a4b1cc43d8a2fdeefd1575a",
 f"{STEP_REL}/logs/task-start-compat-step44.log":"6b8d062dc6153d583795f18a1e9925225727651a7a28f507b305a381d0609db0",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step44.log":"b6b8eb7b88870088d9e559cdf9444b12907864eda7273a789dc27ccc17f8e7a6",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step44.log":"de9b1581e244eeec6d872dcdbca5c7c0ab53793c9a78358cf5342621ad43e2f7",
 f"{STEP_REL}/logs/external-checkpoint-copy-round1-step44.log":"6e88b50753d939f507efda391866214dfa7bded5a5084147efb171af77cb4be5",
}
EXCLUDE_NAMES={"libsyncbase44.so","kernel.opt.bc"}
BUILD_EXTRAS=["build/kernel.o"]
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
    for m in ("ретроспектива шага 44 завершена","record: completed","Outcome (шаг 44): ACCEPTED","retrospective-step44.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step44-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step44.log"}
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
    for extra in BUILD_EXTRAS:
        manifest.add(f"{STEP_REL}/{extra}")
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
