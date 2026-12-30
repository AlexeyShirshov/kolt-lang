#!/usr/bin/env python3
"""Step 10 semantic probe (exploratory, outside candidate): try emitting an
object from the accepted PRE-lowering IR with the same llc recipe. The
observation distinguishes the candidate (post-lowering input, outlined
.resume/.destroy/.cleanup symbols) from the pre-lowering module. Whatever
llc does is recorded; this script exits 0 iff a distinguishing observation
was recorded (llc refusal, or an object without the outlined symbols /
with llvm.coro.* undefined symbols)."""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
HOME=os.path.expanduser("~")
L=HOME+"/.local/llvm-14/usr/lib/llvm-14"; BIN=L+"/bin"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
PRE=".pdca/issue-104-105/rv1/step9/ir/pre-lowering.ll"
PRE_SHA="9981efbd43798b5a5d0e2ff35f37c20dde65b3de3b289cc117e6356c803ea18e"
OUT=".pdca/issue-104-105/rv1/step10/probes/pre-lowering.o"
LOG=WT+"/.pdca/issue-104-105/rv1/step10/logs/probe-pre-lowering-object.log"
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def run(argv,timeout=120):
    env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env,timeout=timeout)
    return p.returncode,p.stdout,p.stderr
def main():
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(WT+"/.pdca/issue-104-105/rv1/step10/probes",exist_ok=True)
    records=[]
    def rec(label,argv,timeout=120):
        rc,out,err=run(argv,timeout); records.append((label,argv,rc,out,err)); return rc,out,err
    pre_sha=sha(WT+"/"+PRE)
    llc_argv=[BIN+"/llc","-mtriple=x86_64-pc-linux-gnu","-filetype=obj","-relocation-model=pic","-O0",PRE,"-o",OUT]
    llc_rc,llc_out,llc_err=rec("llc emit from PRE-lowering IR (probe)",llc_argv,180)
    nm_out=""; nm_rc="not-run"
    if llc_rc==0 and os.path.exists(WT+"/"+OUT):
        nm_rc,nm_out,_=rec("llvm-nm -S probe object",[BIN+"/llvm-nm","-S",OUT],60)
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    distinguishes=(pre_sha==PRE_SHA and (llc_rc!=0 or ("llvm.coro." in nm_out) or ("suspend_read.resume" not in nm_out)))
    with open(LOG,"w") as fh:
        fh.write("# Step 10 probe: llc on PRE-lowering IR (outside candidate)\n")
        fh.write(f"started_utc={started}\nended_utc={ended}\n")
        fh.write(f"pre_ir={PRE} sha256={pre_sha} expected={PRE_SHA} match={pre_sha==PRE_SHA}\n")
        fh.write(f"llc_exit={llc_rc}\nnm_exit={nm_rc}\nprobe_object_exists={os.path.exists(WT+'/'+OUT)}\n")
        if os.path.exists(WT+"/"+OUT):
            fh.write(f"probe_object={OUT} sha256={sha(WT+'/'+OUT)} size={os.path.getsize(WT+'/'+OUT)}\n")
        fh.write(f"DISTINGUISHES_FROM_CANDIDATE={distinguishes}\n")
        fh.write("--- command records ---\n")
        for label,argv,rc,out,err in records:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(out if out else "(empty)\n"))
            if err: fh.write("stderr:\n"+err)
    print(f"probe llc_exit={llc_rc} nm_exit={nm_rc} distinguishes={distinguishes} log=.pdca/issue-104-105/rv1/step10/logs/probe-pre-lowering-object.log")
    return 0 if distinguishes else 1
if __name__=="__main__":
    sys.exit(main())
