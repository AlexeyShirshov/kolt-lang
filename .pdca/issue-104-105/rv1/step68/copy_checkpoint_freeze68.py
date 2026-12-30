import pathlib, hashlib, datetime, shutil, subprocess, os, sys
root=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105')
src=root/'.pdca/status/issue-104-105.md'
dst=pathlib.Path('/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md')
logp=root/'.pdca/issue-104-105/rv1/step68/logs/external-checkpoint-copy-freeze-step68.log'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def stat_line(p):
    st=pathlib.Path(p).stat()
    mt=datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).astimezone(datetime.timezone(datetime.timedelta(hours=5))).strftime('%Y-%m-%d %H:%M:%S +0500')
    return st.st_size, mt
lines=[]
def log(s=""):
    lines.append(s); print(s)
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
log(f"external-checkpoint-copy-freeze-step68 UTC={now}")
log(f"argv: python3 .pdca/issue-104-105/rv1/step68/copy_checkpoint_freeze68.py (shutil.copyfile equivalent of cp; then cmp subprocess)")
log(f"source={src}")
log(f"external={dst}")
dst.parent.mkdir(parents=True, exist_ok=True)
# cp equivalent (record exit 0 on success)
try:
    shutil.copyfile(src, dst)
    cp_exit=0
except Exception as e:
    cp_exit=1; log(f"cp FAILED: {e}")
log(f"cp_exit={cp_exit}")
r=subprocess.run(['cmp',str(src),str(dst)])
log(f"cmp_exit={r.returncode} argv=cmp {src} {dst}")
ssize,smt=stat_line(src); dsize,dmt=stat_line(dst)
log(f"source_sha256={sha(src)} size={ssize} mtime={smt}")
log(f"external_sha256={sha(dst)} size={dsize} mtime={dmt}")
log(f"identical={sha(src)==sha(dst) and r.returncode==0 and cp_exit==0}")
log("status unchanged after copy in this dispatch until fresh primary attestation; no ready receipt issued")
logp.parent.mkdir(parents=True, exist_ok=True)
logp.write_text("\n".join(lines)+"\n",encoding='utf-8')
sys.exit(0 if (cp_exit==0 and r.returncode==0 and sha(src)==sha(dst)) else 1)
