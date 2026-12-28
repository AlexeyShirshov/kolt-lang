import pathlib, subprocess, sys, datetime
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
s69_rel='.pdca/issue-104-105/rv1/step69'
s69=root/s69_rel
def git(*args,check=False):
    r=subprocess.run(['git',*args],cwd=root,capture_output=True,text=True)
    if check and r.returncode!=0:
        print(f"GIT FAIL {args} rc={r.returncode}\n{r.stdout}\n{r.stderr}"); sys.exit(1)
    return r
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
print(f"commit_local69 UTC={now}")
head=git('rev-parse','HEAD').stdout.strip(); branch=git('branch','--show-current').stdout.strip()
print(f"HEAD_before={head} branch={branch}")
assert branch=='experiment/104-105-native-async', branch
assert head=='bdb5f420d051372527ac1b06c25d3a796aef533f', head
# explicit narrow manifest: status + plan69 + all step69 evidence/source text;
# exclude transient executables/shared libs/caches/obj/bin/core/secrets.
EXCLUDE_SUFFIX={'.so','.pyc','.dll','.exe','.o','.bc','.dylib','.a'}
manifest=[]; excluded=[]
for p in sorted(s69.rglob('*')):
    if p.is_dir(): continue
    rel=str(p.relative_to(root))
    parts=rel.split('/')
    if '__pycache__' in parts or 'obj' in parts or 'bin' in parts:
        excluded.append(rel); continue
    if p.suffix in EXCLUDE_SUFFIX or p.name=='core' or p.name.startswith('core.'):
        excluded.append(rel); continue
    # transient build outputs in build/ subdirectories (host/fixture/inspector out dirs)
    if rel.startswith(s69_rel+'/build/') and rel[len(s69_rel+'/build/'):] .find('/')>=0:
        excluded.append(rel); continue
    manifest.append(rel)
manifest.append('.pdca/status/issue-104-105.md')
manifest.append('.pdca/issue-104-105/rv1/plan-step69-boundary.md')
manifest=sorted(set(manifest))
print(f"manifest_count={len(manifest)} excluded_count={len(excluded)}")
for m in manifest: print(f"  {m}")
print("excluded sample:", excluded[:8])
# safety: no binary suffix in manifest, no secrets-looking names
assert all(pathlib.Path(m).suffix not in EXCLUDE_SUFFIX for m in manifest)
assert not any('secret' in m.lower() or m.endswith('.pem') or m.endswith('.key') for m in manifest)
r=git('add','-f','--',*manifest)
print(f"git_add_exit={r.returncode} {r.stderr.strip()}")
if r.returncode!=0: sys.exit(1)
staged=[l for l in git('diff','--cached','--name-only').stdout.splitlines() if l.strip()]
print(f"staged_count={len(staged)} staged_eq_manifest={sorted(staged)==manifest}")
extra=[l for l in staged if l not in manifest]; missing=[l for l in manifest if l not in staged]
print(f"staged_extra={extra} staged_missing={missing}")
if sorted(staged)!=manifest: sys.exit(1)
bad=[]
for rel in manifest:
    wo=git('hash-object','--',rel).stdout.strip()
    idx=git('rev-parse',f':{rel}').stdout.strip()
    if wo!=idx: bad.append((rel,wo,idx))
print(f"index_blob_verified={len(manifest)-len(bad)}/{len(manifest)} bad={bad[:5]}")
if bad: sys.exit(1)
msg="issue-104-105 Step 69: accepted G1 concurrent slot-reuse protection (ACT closed)"
r=git('commit','-m',msg)
print(f"commit_exit={r.returncode}\n{r.stdout.strip()}\n{r.stderr.strip()}")
if r.returncode!=0: sys.exit(1)
newhead=git('rev-parse','HEAD').stdout.strip()
print(f"COMMIT_SHA={newhead}")
bad2=[]
for rel in manifest:
    wo=git('hash-object','--',rel).stdout.strip()
    cb=git('rev-parse',f'HEAD:{rel}').stdout.strip()
    if wo!=cb: bad2.append((rel,wo,cb))
print(f"committed_blob_verified={len(manifest)-len(bad2)}/{len(manifest)} bad={bad2[:5]}")
st=git('status','--porcelain=v1')
print(f"status_porcelain_after=\n{st.stdout.strip() or '(clean)'}")
print(f"clean_tracked={st.stdout.strip()==''}")
if bad2 or st.stdout.strip()!='': sys.exit(1)
print("COMMIT_LOCAL69_OK")
