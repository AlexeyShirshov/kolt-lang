#!/usr/bin/env python3
"""Local autocommit of ACCEPTED Step 63 only (after ACT closure write).
Narrow explicit manifest: status + plan-step63-boundary + boundary/freeze
checkpoint logs + accepted step63 paths (observation/do-report, CHECK
accepted report, independence, retrospective pinned+ready, pending packet +
ready receipt, Kolt sample+probes, compiler/bridge byte-identical to
Steps 31/61/62, fixture-faultinline derived + fixture-faultdiag
byte-identical to Step 61/62, host/inline-host/completed-host/inspector
sources with faultinline mode, canonical migrationawait IR/object +
capability + metadata descriptor, reproducible scripts, text logs incl.
first-failed).
Excluded: shared libraries (libfaultawait.so), executables/caches
(build/*-out, obj/bin/out trees, probe intermediates), __pycache__/core —
reproducible sources/scripts/text logs persist.
Verifies root/HEAD/branch, ACT-closed markers, accepted hashes,
credential scan, staged/committed blob hashes; commits locally. No
candidate edits, no push/fetch/remote/tracking/publication, no tests,
no external refresh. Writes logs/commit-local-step63.log after committing."""
import hashlib, os, re, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STATUS_REL=".pdca/status/issue-104-105.md"
RV1_REL=".pdca/issue-104-105/rv1"
STEP_REL=RV1_REL+"/step63"
HEAD_BEFORE="eada4cf71e53660bdf91300a3c59b50fdcb9e823"
MESSAGE="issue-104-105 Step 63: accepted inline-fault slice (ACT closed)"
CRED=[re.compile(p) for p in (r"BEGIN [A-Z ]*PRIVATE KEY", r"ghp_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[bpars]-[A-Za-z0-9-]{10,}")]
EXPECTED={
 f"{RV1_REL}/plan-step63-boundary.md": "e85f98d9f1a8fd45cc9a4585d091726cc7d351d79af36d622683629df7f9c955",
 f"{STEP_REL}/observation-step63.md": "0822798237714d04a24166fa6e23fb595615d33589c7356caa60541fedd39186",
 f"{STEP_REL}/do-report-step63.md": "2337eabd601e491bfadab7d5d97e1fa5b656ef4a63c9c73ecaaba2b670287ee4",
 f"{STEP_REL}/samples/migrationawait.kolt": "40a925bad38644880a4e74613944fce133b6bfce0e7847baab9b48d351b110e4",
 f"{STEP_REL}/compiler/kolt_fault_native.py": "0f5554bc9cae164039a11e43d2d1040348a72e1371b6c133fd566ab6af1b31a0",
 f"{STEP_REL}/bridge/bridge.c": "e18345847fc62546242ed67b64d68be3cc76118dd1db30f54f1d807565fca4f5",
 f"{STEP_REL}/fixture-faultinline/Reader.cs": "bc3f937da4cc5de24c3d1dc402264ff420d7f752ecd18954eeeb68180a1342fd",
 f"{STEP_REL}/fixture-faultdiag/Reader.cs": "92dd4a608379a9dfe087b1f755bc6ec0fece0eaf2df6931e6b797cb1876ac28a",
 f"{STEP_REL}/host/Program.cs": "50d3333841e419276959e217ca56281536286be32f3c1d4c423fe5c0dcc41fac",
 f"{STEP_REL}/inspector/Program.cs": "8016d9ffa69fb0a54edf223ea277ef0cfa7c17206e7e6decaff746f2ad3a54eb",
 f"{STEP_REL}/build/migrationawait.ll": "5a365b6d9780ef89cbbc2ad168f1cfa5e38a0ab0642042faf429541dfd75afad",
 f"{STEP_REL}/build/migrationawait-lowered.ll": "97ed190aeeb69659f81944bef6569400bc54b64dec7700e46b1d7e2e54aa01ba",
 f"{STEP_REL}/build/migrationawait.o": "da748ad4d3bd86e7380bc0f1a6598a849ed5378c81bd200e9a0a8469d1bbe000",
 f"{STEP_REL}/build/faultawait-capability.json": "e5a30c9a503dbc57710727e0db690ed2ceabe5616e2c78f94645faf294e1e28b",
 f"{STEP_REL}/build/metadata-descriptor.json": "222b103a3fb15f3520b59f7fc212b66411e8710aeb2da17fa851272f29c51308",
 f"{STEP_REL}/check-report-step63-accepted.md": "f2ac0ce111ace5d62eca109632848d89bdd1265fa77a3874b359275f4eb0c0db",
 f"{STEP_REL}/check-independence-actual-runs-step63.md": "78ba654b095a933c00f24c81b9c660242329ec8f7885d43b536283a35bc621fb",
 f"{STEP_REL}/retrospective-step63.md": "b9238f06bdf848f244b5d7796de4b77d329b30bdc1637c5113f24fb61d7ee80d",
 f"{STEP_REL}/retrospective-step63-ready.md": "12ebd35b2895e5760aac084bbb219c32106633be029cae5a679d374a242a75cb",
 f"{STEP_REL}/check-receipt-step63-ready.md": "2404a966789d2d299fdffe2ffce699c64033138eca1e417b0571e5cf0d6a7c91",
 f"{STEP_REL}/check-packet-step63-pending-attestation.md": "a2f4ace4d4fc8520e7dcffd7aff1e577f2ad061286628a8af32d74269eb8425b",
 f"{STEP_REL}/logs/verify-step63.log": "743616b22e95c1a9d0a41d869b5306490aa1deceef375bea4ce40b970553f05f",
 f"{STEP_REL}/logs/compat-step63.log": "0055cf837d237736705ba5025d18819c7239416ec51ab90b75c1d9fed8e4f410",
 f"{STEP_REL}/logs/task-start-compat-step63.log": "ab6dcc744600cf0a88cb43dbad214044a8e02a690e83b3801ec74f99adee2e4d",
 f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step63.log": "fed60dccd3b2942be6e11f19edf0153dfea4295d0ac385a7284811094093f921",
 f"{STEP_REL}/logs/external-checkpoint-copy-freeze-step63.log": "f158c3009898a576457321f9bd7f2546387fe5daeb85fb339d776fb6d2b990b9",
}
EXCLUDE_EXT=(".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")
BUILD_EXTRAS=["build/migrationawait.o","build/migrationawait.ll","build/migrationawait-lowered.ll","build/faultawait-capability.json","build/metadata-descriptor.json"]
def git(args, check=True):
    p=subprocess.run(["git"]+args, cwd=WT, capture_output=True)
    if check and p.returncode!=0:
        print(f"git {' '.join(args)} FAILED exit={p.returncode} stderr={p.stderr.decode(errors='ignore').strip()}"); sys.exit(1)
    return p
def gitt(args):
    return git(args).stdout.decode().strip()
def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()
def sha_file(rel):
    return sha_bytes(open(os.path.join(WT,rel),"rb").read())
def main():
    out_lines=[]
    def log(*a):
        s=" ".join(str(x) for x in a)
        out_lines.append(s)
        print(s)
    assert gitt(["rev-parse","--show-toplevel"])==WT
    assert gitt(["rev-parse","HEAD"])==HEAD_BEFORE
    assert gitt(["branch","--show-current"])=="experiment/104-105-native-async"
    status_text=open(os.path.join(WT,STATUS_REL),encoding="utf-8").read()
    for m in ("ретроспектива шага 63 завершена","`record: completed`","Outcome (шаг 63): ACCEPTED","retrospective-step63.md"):
        if m not in status_text:
            print(f"HOLD: ACT closure marker missing: {m}"); return 1
    for rel,want in EXPECTED.items():
        if sha_file(rel)!=want:
            print(f"HOLD: hash mismatch {rel} got {sha_file(rel)}"); return 1
    manifest={STATUS_REL, f"{RV1_REL}/plan-step63-boundary.md", f"{RV1_REL}/logs/external-checkpoint-copy-boundary-step63.log"}
    excluded=set()
    for dirpath,dirnames,filenames in os.walk(os.path.join(WT,STEP_REL)):
        dirnames[:]=[d for d in dirnames if d not in ("__pycache__","obj","bin","out","build") and not d.endswith("-out")]
        for fn in filenames:
            full=os.path.join(dirpath,fn)
            rel=os.path.relpath(full,WT).replace(os.sep,"/")
            if fn.startswith("core") or fn.endswith(".core"):
                excluded.add(rel); continue
            if not os.path.isfile(full) or os.path.islink(full):
                excluded.add(rel); continue
            if fn.endswith(EXCLUDE_EXT):
                excluded.add(rel); continue
            manifest.add(rel)
    for extra in BUILD_EXTRAS:
        manifest.add(f"{STEP_REL}/{extra}")
    manifest=sorted(manifest)
    for rel in manifest:
        data=open(os.path.join(WT,rel),"rb").read()
        is_obj=rel.endswith(".o")
        if data[:4]==b"\x7fELF" and not is_obj:
            print(f"HOLD: unexpected ELF binary in manifest: {rel}"); return 1
        if rel.endswith((".dll",".pdb",".exe",".so",".a",".dylib",".pyc",".bc",".bin",".nettrace")):
            print(f"HOLD: binary object in manifest: {rel}"); return 1
        if os.path.basename(rel).startswith("core"):
            print(f"HOLD: core dump in manifest: {rel}"); return 1
        if "__pycache__" in rel or "/obj/" in rel:
            print(f"HOLD: cache/temp path in manifest: {rel}"); return 1
        if not is_obj:
            text=data.decode("utf-8",errors="ignore")
            for pat in CRED:
                if pat.search(text):
                    print(f"HOLD: credential pattern {pat.pattern} in {rel}"); return 1
    log(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
    for rel in sorted(excluded):
        log(f"  EXCLUDED {rel}")
    for rel in manifest:
        log(f"  {rel} sha256={sha_file(rel)}")
    pre=gitt(["diff","--cached","--name-only"]).split()
    if pre:
        print(f"HOLD: pre-staged paths exist: {pre}"); return 1
    git(["add","-f","--"]+manifest)
    staged=sorted(gitt(["diff","--cached","--name-only"]).split())
    if staged!=manifest:
        print(f"HOLD: staged != manifest\nstaged={staged}\nmanifest={manifest}"); git(["reset","-q"]); return 1
    for rel in manifest:
        blob=git(["show",":"+rel]).stdout
        if sha_bytes(blob)!=sha_file(rel):
            print(f"HOLD: staged blob != working {rel}"); git(["reset","-q"]); return 1
    log("staged_blobs_verified=all")
    p=subprocess.run(["git","commit","-m",MESSAGE],cwd=WT,capture_output=True,text=True)
    log(f"commit_exit={p.returncode}")
    log(p.stdout.strip())
    if p.returncode!=0:
        print(p.stderr.strip()); return p.returncode
    new_head=gitt(["rev-parse","HEAD"])
    committed=sorted(gitt(["show","--name-only","--format=","HEAD"]).split())
    if committed!=manifest:
        print(f"HOLD: committed != manifest\ncommitted={committed}"); return 1
    for rel in manifest:
        blob=git(["show",f"HEAD:{rel}"]).stdout
        if sha_bytes(blob)!=sha_file(rel):
            print(f"HOLD: committed blob != accepted working {rel} sha={sha_bytes(blob)}"); return 1
    log("committed_blobs_verified=all")
    tracked=git(["status","--porcelain=v1","--untracked-files=no"]).stdout.decode()
    full=git(["status","--porcelain=v1"]).stdout.decode()
    log(f"new_head={new_head}")
    log(f"committed_count={len(committed)}")
    log(f"tracked_porcelain={'CLEAN' if tracked.strip()=='' else tracked!r}")
    log(f"full_porcelain_lines={len([ln for ln in full.splitlines() if ln.strip()])}")
    logpath=os.path.join(WT,STEP_REL,"logs/commit-local-step63.log")
    open(logpath,"w",encoding="utf-8").write("\n".join(out_lines)+"\n")
    log(f"commit_log_written={logpath} (post-commit, untracked)")
    return 0

if __name__=="__main__":
    sys.exit(main())
