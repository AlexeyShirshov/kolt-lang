#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 43 only (after ACT closure write).
Narrow explicit manifest: status + plan-step43-boundary + boundary/freeze
checkpoint logs + accepted step43 paths (observation/do-report final,
CHECK accepted, independence, retrospective ready+pinned, Kolt sample +
successor compiler + bridge + host/fixture/inspector sources, generated
sources + IR + descriptor + canonical mixedsync.o, reproducible scripts,
all text logs incl. preserved first-failed measurement constructions,
per-run text evidence events/anchors/clocks/calls/run/decode logs,
packets/receipts). Excluded: shared libraries (libcallbacksync.so in
build/host-out/generated-out copies), dotnet build caches (obj/bin/out
trees, build/*-out), bulky binary trace payloads runs/*/raw.nettrace and
first-failed raw traces, probe IR outputs under build/, __pycache__/core/
secrets — reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally.
No candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step43"
HEAD_BEFORE="e1cf6e623dc50ece767aa1bbcdbf2d21eb3cf46a"
MESSAGE="issue-104-105 Step 43: accepted callback-entry-delay series (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step43-boundary.md":"aa25457762bf35255b232ffae10ff2a285eb36e1f3c4b0272975b2032e8212d7",
 f"{STEP_REL}/observation-step43.md":"a61a1d3d86cef80872129a53ae377af50d0778369ab23cd5bc1f29efc34e5f6d",
 f"{STEP_REL}/do-report-step43.md":"1fee19a3639f4031d788b9043c9dc714290a01b1c6f0b02dd9cf831fabca13af",
 f"{STEP_REL}/samples/mixedsync.kolt":"cff9a13d99b04bab3d82db5ff9335cb85da7e33d928af590d439b8d02b0b38fb",
 f"{STEP_REL}/compiler/kolt_callback_native.py":"e8e4bcaea129aa17fa8dc23ebcf9aede840c45ce0b485a70f69f83fc70e6fc20",
 f"{STEP_REL}/bridge/bridge.c":"ff26cd143b6647f7f02d6d678d5ec2d3521d654c600c3470de249889529fe526",
 f"{STEP_REL}/host/Program.cs":"679631bb8f7dc8651cae1bf71bcd2de7f70ef38107bcc8b3c82f4317bec46d2c",
 f"{STEP_REL}/build/mixedsync.o":"b800bb4e0149200554f85a6d2842322af50f106febb8997b9b6bdb54a707fcf3",
 f"{STEP_REL}/build/mixedsync.ll":"27383161967886ffe4d529793b93514ba58e542013354f7e08170eb41935abba",
 f"{STEP_REL}/build/generated/ManagedCaller.cs":"41cc99cd264d47812246f7221e748723a05eebadb3601cd8505789257d13c8ca",
 f"{STEP_REL}/build/metadata-descriptor.json":"9e16c62b832699c1208cf9a678d5c25a8bff1b3de85369648dd8448dac0eb574",
 f"{STEP_REL}/check-report-step43-accepted.md":"6ee4e58f924abeff07906078743607bf72606ca8a780dcc7e8b47dd833d60bf4",
 f"{STEP_REL}/check-independence-actual-runs-step43.md":"4898fd0d3d1298ccedab379cab7268873ec28dc0eeca14e51422a3ad57e75df5",
 f"{STEP_REL}/retrospective-step43.md":"a21240705c339b57d8fa1fc0ad2120123c5c6f33ca11533034af0e9754f82262",
 f"{STEP_REL}/retrospective-step43-ready.md":"563cb4b0b0d6f6fd0063eb7a14a2edd6893308033fadd0a6534cdef6a3dc1f90",
 f"{STEP_REL}/check-receipt-step43-ready.md":"3a80b3e77105494a92f195faf7c0e871dfdfb42ee9adea9b0977320e918f52fd",
 f"{STEP_REL}/check-packet-step43-pending-attestation.md":"452855ffa8d31448e600af2470b532b7a28a80f030cb3c55b73fe55ca404bd76",
 f"{STEP_REL}/logs/verify-step43.log":"9d1555f2937980add173d511375e79a2ee4bc60bb3ee7f2b25dff3226db995c9",
 f"{STEP_REL}/logs/analysis43.json":"10ee4682dcbc04cda4dd9c67855ec878eccd686c97283e876c31855d86695407",
 f"{STEP_REL}/logs/compat-step43.log":"bdbc8522c1d16c3fc08ba466be9642275314eb1e49294e3abb1cd6ba33606f19",
 f"{STEP_REL}/logs/task-start-compat-step43.log":"2e750d23b230bf8faf91bbb54af22b8170450622b67fc6cae7e445fcce49048a",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step43.log":"922c171948c34b3311eb24ccb91de2e1a3240465c94c567e3636de5c1b93d63c",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step43.log":"63b20fd21a1b010947a707e360b6b72d8536d6cea5bb4101e58d19bebbcff2c4",
}
EXCLUDE_NAMES={"libcallbacksync.so","raw.nettrace","mixedsync.opt.bc"}
BUILD_EXTRAS=["build/mixedsync.o","build/mixedsync.ll","build/generated/ManagedCaller.cs",
              "build/generated/MixedGenerated.csproj","build/metadata-descriptor.json",
              "build/mixedsync-capability.json"]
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
    for m in ("ретроспектива шага 43 завершена","record: completed","Outcome (шаг 43): ACCEPTED","retrospective-step43.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step43-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step43.log"}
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
