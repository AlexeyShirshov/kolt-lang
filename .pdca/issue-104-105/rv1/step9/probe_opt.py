#!/usr/bin/env python3
import datetime,hashlib,os,subprocess,sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
HOME=os.path.expanduser("~")
L=HOME+"/.local/llvm-14/usr/lib/llvm-14"; OPT=L+"/bin/opt"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
def sha(p):
    try:return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except:return "MISSING"
def main():
    src=sys.argv[1]; out=sys.argv[2]; log=sys.argv[3]; label=sys.argv[4] if len(sys.argv)>4 else "opt-probe"
    passes=sys.argv[5:] if len(sys.argv)>5 else ["-coro-early","-coro-split","-coro-elide","-coro-cleanup"]
    argv=[OPT]+passes+["-S",src,"-o",out]
    env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env,timeout=60)
    now=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # counts
    txt=""
    try: txt=open(WT+"/"+out).read()
    except: pass
    with open(WT+"/"+log,"w") as fh:
        fh.write(f"# step9 {label}\nrecorded_utc={now}\nargv={argv!r}\nLD_LIBRARY_PATH={LD}\nexit={p.returncode}\n")
        fh.write(f"src={src} sha256={sha(WT+'/'+src)}\nout={out} sha256={sha(WT+'/'+out)} size={len(txt)}\n")
        fh.write(f"contains_coro_suspend={txt.count('llvm.coro.suspend')}\ncontains_resume_fn={'suspend_read.resume' in txt}\ncontains_destroy_fn={'suspend_read.destroy' in txt}\npresplit_present={'coroutine.presplit' in txt}\n")
        fh.write("stdout:\n"+(p.stdout or "(empty)\n")+"stderr:\n"+(p.stderr or "(empty)\n"))
    print(f"{label} exit={p.returncode} suspend_calls={txt.count('llvm.coro.suspend')} resume_fn={'suspend_read.resume' in txt} log={log}")
    return p.returncode
if __name__=="__main__": sys.exit(main())
