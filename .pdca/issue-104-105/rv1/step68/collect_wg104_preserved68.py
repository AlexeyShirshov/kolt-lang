import pathlib, subprocess, hashlib, datetime, json, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s68=root/'.pdca/issue-104-105/rv1/step68'
STEP23='65a4c180e8251d6e7321ae925b1e27329a9c28de'
def git(*args):
    r=subprocess.run(['git',*args],cwd=root,capture_output=True,text=True)
    return r.returncode, r.stdout, r.stderr
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
lines=[]
def log(s=""): lines.append(s); print(s)
log(f"wg104-preserved-since-step23 round 1 (evidence-only) UTC={now}")
log(f"argv_scope: git ls-tree -r --name-only {STEP23} -- .pdca/issue-104-105/rv1/")
rc,out,err=git('ls-tree','-r','--name-only',STEP23,'--','.pdca/issue-104-105/rv1/')
log(f"ls-tree exit={rc} stderr={err.strip()!r}")
paths=[l for l in out.splitlines() if l.strip()]
log(f"scope_paths_at_step23_commit={len(paths)}")
log("scope_definition: every path present at Step 23 closure commit 65a4c180e8251d6e7321ae925b1e27329a9c28de under .pdca/issue-104-105/rv1/ (accepted #104 result tree incl. step1 baseline/root originals and steps 2-23 artifacts). Living status .pdca/status/issue-104-105.md excluded (outside rv1/, legitimately advanced by later steps). No exhaustive file manifest exists in step23/final-report-104.md (its tables pin selected hashes); the closure-commit tree is therefore the manifest basis — limit stated in result.")
rc2,head,_=git('rev-parse','HEAD'); head=head.strip()
log(f"HEAD={head} rev-parse exit={rc2}")
rc3,subj,_=git('log','-1','--format=%s',STEP23); log(f"step23_commit_subject={subj.strip()!r} exit={rc3}")
divergences=[]; compared=0; missing=[]
for p in paths:
    compared+=1
    rcA,blobA,_=git('rev-parse',f'{STEP23}:{p}')
    rcB,blobB,_=git('rev-parse',f'HEAD:{p}')
    if rcB!=0:
        missing.append(p); divergences.append(f"MISSING_AT_HEAD {p} (step23 blob {blobA.strip()})")
    elif blobA.strip()!=blobB.strip():
        divergences.append(f"BLOB_DIFFERS {p} step23={blobA.strip()} head={blobB.strip()}")
log(f"compared={compared} divergences={len(divergences)} missing={len(missing)}")
for d in divergences[:50]: log(f"  {d}")
# cross-check diff name-status kinds under rv1 between commits
rc4,out4,_=git('diff','--name-status',f'{STEP23}..HEAD','--','.pdca/issue-104-105/rv1/')
kinds={}
for l in out4.splitlines():
    if l.strip(): kinds[l.split('\t')[0]]=kinds.get(l.split('\t')[0],0)+1
log(f"git diff --name-status {STEP23}..HEAD -- .pdca/issue-104-105/rv1/ exit={rc4} status_kinds={kinds} (A = post-step23 additions steps24+; M/D would be divergences)")
# key artifact sha256 bindings at HEAD
for rel in ['step23/final-report-104.md','step23/check-report-step23-accepted.md','plan-r1.md','scout-issue-104.md','scout-issue-105.md','check-receipt-step1-ready.md','baseline-b1-b4-corrected-n3.md']:
    fp=root/'.pdca/issue-104-105/rv1'/rel
    log(f"key {rel} sha256={sha(fp) if fp.exists() else 'MISSING'} size={fp.stat().st_size if fp.exists() else -1}")
# step23-report manifest limit evidence: count hash pins in final-report-104
fr=(root/'.pdca/issue-104-105/rv1/step23/final-report-104.md').read_text(encoding='utf-8')
log(f"final-report-104 sha256 pin mentions (64-hex tokens)={len(set(__import__('re').findall(r'[0-9a-f]{64}', fr)))} distinct — report tables pin selected artifacts, not an exhaustive 1001-path manifest")
verdict = "PRESERVED" if not divergences else "DIVERGENCES_FOUND"
log(f"RESULT wg104-preserved-since-step23 round1: {verdict} compared={compared} divergences={len(divergences)} scope=step23-commit-tree-under-rv1 (status excluded)")
(s68/'logs/wg104-preserved-step68.log').write_text("\n".join(lines)+"\n",encoding='utf-8')
(s68/'wg104-preserved-manifest-step68.json').write_text(json.dumps({"step23_commit":STEP23,"head":head,"scope":"all paths at step23 commit under .pdca/issue-104-105/rv1/","compared":compared,"divergences":divergences,"diff_kinds":kinds,"utc":now},indent=2),encoding='utf-8')
print(f"wrote logs/wg104-preserved-step68.log sha256={sha(s68/'logs/wg104-preserved-step68.log')}")
sys.exit(0 if not divergences else 1)
