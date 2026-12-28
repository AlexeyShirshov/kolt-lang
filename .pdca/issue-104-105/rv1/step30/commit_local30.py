#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 30 only (after ACT closure write).
Narrow explicit manifest: status + plan-step30-boundary + boundary/freeze
checkpoint logs + accepted step30 paths (observation, do-report,
isolated compiler, native bridge, .kolt samples, fixture-completed/
fixture-pending/fixture-inline/host/host-completed/host-pending/
host-inline/inspector sources, canonical generated IR/objects/
descriptor/capability, reproducible scripts, all run logs incl.
regression receipt and preserved sensitivity snapshots, packets/
receipts, accepted CHECK verdict, independence, retrospective
ready+pinned).
Excluded: temporary executables (build/native-*), shared libraries
(build/libhandoffawait.so, preserved sensitivity libs), dotnet build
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
STEP_REL=RV1_REL+"/step30"
HEAD_BEFORE="23821e10b73408c46caf888862addb9f81aade60"
MESSAGE="issue-104-105 Step 30: accepted CLR handoff orderings (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY",r"ghp_[A-Za-z0-9]{20,}",r"github_pat_[A-Za-z0-9_]{20,}",r"AKIA[0-9A-Z]{16}",r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step30-boundary.md":"3dad7c2635c2e9ca72344926016d53e7fe35ffe480908d19f94f0aace5bb00ab",
 f"{STEP_REL}/observation-step30.md":"5745cdafd8e270ced0f056e872bbeb353c4aee7fe497f71d692051002f39f24e",
 f"{STEP_REL}/do-report-step30.md":"3d861463ffc5307efeec07895ac82bdac5729c011a228c160f8a8ec92e3fa050",
 f"{STEP_REL}/compiler/kolt_handoff_native.py":"333996acd993391860449edae7c8d0665f88ce262b0bea19400478ab060f786b",
 f"{STEP_REL}/bridge/bridge.c":"8a802f9a3c70ad13f0a5cbc760ec04260e7faa7273d3ba0fa80e1a686e2d55d8",
 f"{STEP_REL}/host/Program.cs":"8ca39b8373641ee65e0d6d0a7696a05712c0d78146d25f15927994bab02d0de5",
 f"{STEP_REL}/fixture-completed/Reader.cs":"7220b2e27c4fb1db1f57acc421c296483bf0e1085f6f70473b834939709e90c3",
 f"{STEP_REL}/fixture-pending/Reader.cs":"534d95e8d75fb8803d78e16d62e77a9b771bec3118149d8b09d3ae2eb27feb91",
 f"{STEP_REL}/fixture-inline/Reader.cs":"f1e54802585a1379fcb5c8fd2ac448d8a5e33801eddbad947080c1db94b7af27",
 f"{STEP_REL}/check-report-step30-accepted.md":"22093e46edf7e8d999dcbf0da272dea94ef3a458bcf8cdcd32f987d3c5cba1a4",
 f"{STEP_REL}/check-independence-actual-runs-step30.md":"8739e7a1bde41ff67ed12119acc46b652058585974491cd4f07095d7ba2087d0",
 f"{STEP_REL}/retrospective-step30.md":"4521b163061f9dae8ed8bdea22c954cde4c0bd31e45afb276193b6e92ac3b696",
 f"{STEP_REL}/retrospective-step30-ready.md":"33914a35b444226b56581e0577c293d1c53005b5ace88ca3222476f8f3fc364b",
 f"{STEP_REL}/check-receipt-step30-ready.md":"d06b03ba764ea8f461d1febc0e703bf98e05c1a29476d3c53412115757a5ccf6",
 f"{STEP_REL}/check-packet-step30-pending-attestation.md":"a51a26366897067dbf42cadc5eddbfef2d771b71a0f4162daad6b21d62678781",
 f"{STEP_REL}/logs/verify-step30.log":"0152bb2dac245eeae2fd1b2aebe8d9fe7da9940b00908b53feb264f18d8d5aef",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step30.log":"77d958c67f8f4a191db54d3fb05fbb8a9d57e72b515f8a471bf21310dd372bd8",
 f"{RV1_REL}/logs/external-checkpoint-copy-freeze-step30.log":"0e3063e4402407d31f17101dd97038076c33493adc3c18f5bfd34fed8f943847",
}
EXCLUDE_NAMES={"native-int-v1","native-int-v2","libhandoffawait.so"}
PRUNE_DIRS={"__pycache__","work","obj","bin","out","host-out","fixture-out","inspector-out","host-completed-out","host-pending-out","host-inline-out","fixture-completed-out","fixture-pending-out","fixture-inline-out"}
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
    for m in ("ретроспектива завершена","record: `completed`","Outcome (шаг 30): ACCEPTED","retrospective-step30.md","DT_TEXTREL"):
        if m not in status_text: print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want: print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step30-boundary.md"}
    for lg in ("external-checkpoint-copy-boundary-step30.log","external-checkpoint-copy-freeze-step30.log"):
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
