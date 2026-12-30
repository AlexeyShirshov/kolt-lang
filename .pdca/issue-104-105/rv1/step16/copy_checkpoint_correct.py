#!/usr/bin/env python3
"""Refresh the standing designated external checkpoint for Step 16
CORRECTIVE freeze (n=2). Copies the final corrected status to the
external path, compares bytewise, writes
logs/external-checkpoint-copy-corrective-step16.log (in rv1/logs).
Status is NOT modified by this script. Exit 0 iff cp==0 and cmp==0 and
hashes identical."""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
SRC=WT+"/.pdca/status/issue-104-105.md"
DST="/home/alex/sources/kolt-lang-worktrees/issue-104-105-checkpoint/issue-104-105.md"
LOG=WT+"/.pdca/issue-104-105/rv1/logs/external-checkpoint-copy-corrective-step16.log"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def main():
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cp=subprocess.run(["cp","--",SRC,DST],capture_output=True,text=True)
    cmp_p=subprocess.run(["cmp","--",SRC,DST],capture_output=True,text=True)
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    h1,h2=sha(SRC),sha(DST); s1,s2=os.path.getsize(SRC),os.path.getsize(DST)
    head=subprocess.run(["git","rev-parse","HEAD"],cwd=WT,capture_output=True,text=True).stdout.strip()
    branch=subprocess.run(["git","branch","--show-current"],cwd=WT,capture_output=True,text=True).stdout.strip()
    ok=(cp.returncode==0 and cmp_p.returncode==0 and h1==h2 and s1==s2)
    with open(LOG,"w") as fh:
        fh.write("# Step 16 corrective freeze external checkpoint copy (n=2)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"source={SRC}\nsize={s1}\nsha256={h1}\n")
        fh.write(f"destination={DST}\nsize={s2}\nsha256={h2}\n")
        fh.write(f"cp_argv={['cp','--',SRC,DST]!r} cp_exit={cp.returncode}\n")
        if cp.stdout or cp.stderr: fh.write(f"cp_stdout={cp.stdout!r} cp_stderr={cp.stderr!r}\n")
        fh.write(f"cmp_argv={['cmp','--',SRC,DST]!r} cmp_exit={cmp_p.returncode}\n")
        if cmp_p.stdout or cmp_p.stderr: fh.write(f"cmp_stdout={cmp_p.stdout!r} cmp_stderr={cmp_p.stderr!r}\n")
        fh.write(f"hashes_identical={h1==h2}\nsizes_identical={s1==s2}\n")
        fh.write(f"head={head}\nbranch={branch}\n")
        fh.write("note: status unchanged after this copy pending fresh primary attestation of the corrective pair; ready receipt only after attestation; no ready receipt is produced by this dispatch.\n")
        fh.write(f"COPY_RESULT={'PASS' if ok else 'FAIL'}\n")
    print(f"copy_exit={cp.returncode} cmp_exit={cmp_p.returncode} sha256={h1} size={s1} log={LOG}")
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
