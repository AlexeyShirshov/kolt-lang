#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 20 only (after ACT closure write).
Narrow explicit manifest: status + plan-step20-boundary + boundary/freeze
checkpoint logs + step20 host/interposer sources/recipe/scripts/logs/reports
(incl. CHECK/independence/retrospective, first-failed tooling logs) +
canonical run-001 IR/object + raw traces/analysis/input of all runs.
Excludes generated executables/libraries (host20, alloctrace.so anywhere),
duplicate run-002/003 IR/objects, probes binaries, __pycache__ and core dumps.
Provisioning log, Step 17 gen/host/IR, Step 18/19 hosts+observations, Step 15
host, Step 10 object and Step 9 basis are hash-checked only (already tracked /
retained unchanged), not re-added.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, ELF rejection except the canonical object; stages
with git add -f, verifies staged blobs == working files, commits
locally, verifies committed blobs == accepted working hashes.
No push, no fetch, no remote/tracking changes, no tests, no external
refresh."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step20"
HEAD_BEFORE="931e353f53a6879b3202f5ff6c87d1bf0952717e"
OBJ10_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
PLAN_SHA="450ec4408de0f14ffbfe70f5c56db45f7bb3cb4a8224073d85206a0c22792f2f"
PROV_SHA="99f5866b055964022033f2d6906b7c5a5460c905c452e2f6e1b8f8aa595e6070"
POST17_SHA="8603e0bdc0a576c1168200c962bb143ed88bbb540f448e230bea9b59a2093551"
GEN17_SHA="8bed5904340bef484de97b1c2f73983e4f3ffb65c4980459519d8ed620528638"
HOST17_SHA="bdc19f540a9a0a1e53ddbbc3ae54a26241c4cf0917234752d0a5a321c1d6029d"
HOST15_SHA="d5017dd8f4f1a5e402248206b3662495abe420b2f4cbb0673ae0b61d39dc35f4"
HOST18_SHA="8f073ba8d2a9c8ece0835e5fea8df834dfa4116b7fbd12fce92e9c7f5c7d9eb9"
OBS18_SHA="6ac9cfa4c8b7c5783757790bf10b433d231c971697b799e4b71c11d0c2e4af7a"
HOST19_SHA="42baf0e9111a139104765d1704e33ae53f7aa54e547070e1e63d0c4fccef2721"
OBS19_SHA="798aad53b123e9a688ab4667a88348230056aecbba23a34cd48c0e60c51d3109"
HOST20_SHA="3512ecf517f620ad58182fc5e4588993863bd67a019dab4153fc199471f86ea7"
ALLOC_SHA="56683e64567fc107dabaee63a579168322c056e6c30ee9b85672466c062cb94a"
OBS_SHA="0c9dd81b9e77f74fcec2174d4d6cfc59e9b1ec3a71dbd0bec7da11b55132444f"
O0O_SHA="f47d59bb065035a05240425e9047c9f0c6a2ea998dc1769d75f3e118fec5f2e0"
O0LL_SHA="7bb0bb546f8340b1911b8f555fd921e21f4ce4887f0839a2984707cb207b8f88"
MESSAGE="issue-104-105 Step 20: accepted separated read allocation accounting (ACT closed)"
CANON_OBJ={f"{STEP_REL}/build/run-001/o0.o"}
CANON_EXTRA={f"{STEP_REL}/build/run-001/o0.ll", f"{STEP_REL}/build/run-001/o0.o"}
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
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
    status_text=open(os.path.join(WT,STATUS_REL)).read()
    for m in ("ретроспектива готова","record: `completed`","Outcome (шаг 20): ACCEPTED","retrospective-step20.md"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    expects={STATUS_REL:None,
      f"{RV1_REL}/plan-step20-boundary.md":PLAN_SHA,
      f"{RV1_REL}/logs/provisioning-llvm14-userlocal.log":PROV_SHA,
      f"{RV1_REL}/step10/obj/suspend_read_104.o":OBJ10_SHA,
      f"{RV1_REL}/step17/src/gen17.cpp":GEN17_SHA,
      f"{RV1_REL}/step17/ir/post-lowering.ll":POST17_SHA,
      f"{RV1_REL}/step17/src/host.cpp":HOST17_SHA,
      f"{RV1_REL}/step15/src/host.cpp":HOST15_SHA,
      f"{RV1_REL}/step18/src/host.cpp":HOST18_SHA,
      f"{RV1_REL}/step18/observation-step18.md":OBS18_SHA,
      f"{RV1_REL}/step19/src/host.cpp":HOST19_SHA,
      f"{RV1_REL}/step19/observation-step19.md":OBS19_SHA,
      f"{STEP_REL}/src/host20.cpp":HOST20_SHA,
      f"{STEP_REL}/src/alloctrace.c":ALLOC_SHA,
      f"{STEP_REL}/observation-step20.md":OBS_SHA,
      f"{STEP_REL}/build/run-001/o0.o":O0O_SHA,
      f"{STEP_REL}/build/run-001/o0.ll":O0LL_SHA,
      f"{RV1_REL}/step9/src/gen.cpp":"8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3",
      f"{RV1_REL}/step9/ir/post-lowering.ll":"7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"}
    for rel,want in expects.items():
        if want and sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step20-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step20.log","external-checkpoint-copy-freeze-step20.log"):
        manifest.add(f"{RV1_REL}/logs/{lg}")
    excluded_bins=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__",)]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"): continue
            if not os.path.isfile(full) or os.path.islink(full): continue
            if "/probes/" in rel and not rel.endswith(".cpp"): excluded_bins.add(rel); continue
            if "/build/" in rel:
                keep = (rel in CANON_EXTRA) or fn in ("trace.bin","analysis.json","input.txt")
                if not keep: excluded_bins.add(rel); continue
                # run-002/003 IR/object duplicates excluded (only run-001 canonical)
                if fn in ("o0.ll","o0.o") and "/run-001/" not in rel: excluded_bins.add(rel); continue
            if fn in ("host20","alloctrace.so","worker_probe") or fn.endswith(".so") or fn.endswith(".a"): excluded_bins.add(rel); continue
            manifest.add(rel)
    manifest |= CANON_EXTRA
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_canon_obj = rel in CANON_OBJ
        if data[:4]==b"\x7fELF" and not is_canon_obj: print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if "/build/" in rel and rel not in CANON_EXTRA and os.path.basename(rel) not in ("trace.bin","analysis.json","input.txt"):
            print(f"HOLD: non-canonical build path in manifest: {rel}"); return 1
        if rel.endswith((".so",".a")) or (rel.endswith(".o") and not is_canon_obj):
            print(f"HOLD: binary in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"): print(f"HOLD: core dump in manifest: {rel}"); return 1
        if os.path.basename(rel) in ("host20","worker_probe"): print(f"HOLD: executable in manifest: {rel}"); return 1
        if is_canon_obj: continue
        text=data.decode("utf-8",errors="ignore")
        for pat in CRED:
            if pat.search(text): print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    print(f"manifest_count={len(manifest)} excluded_replaceables={sorted(excluded_bins)}")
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
