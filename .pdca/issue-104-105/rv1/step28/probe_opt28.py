#!/usr/bin/env python3
import os, subprocess, hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S=WT+"/.pdca/issue-104-105/rv1/step28"
L=os.path.expanduser("~/.local/llvm-14")
BIN=L+"/usr/lib/llvm-14/bin"; OPT=BIN+"/opt"
LD=L+"/usr/lib/llvm-14/lib:"+L+"/usr/lib/x86_64-linux-gnu"
env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
SRC=WT+"/.pdca/issue-104-105/rv1/step9/ir/pre-lowering.ll"
def run(argv,out=None):
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env)
    return p
variants=[
 ("verify-only",["-passes=verify"]),
 ("coro-names1",["-passes=coro-early,coro-split,coro-elide,coro-cleanup"]),
 ("coro-names2",["-passes=coroutines,verify"]),
 ("legacy-coro",["--enable-new-pm=0","-coro-early","-coro-split","-coro-elide","-coro-cleanup"]),
 ("legacy-simplify",["--enable-new-pm=0","-simplifycfg"]),
]
log=S+"/logs/probe-opt28.log"
os.makedirs(S+"/logs",exist_ok=True)
with open(log,"w") as fh:
    fh.write(f"# probe opt coroutine lowering on step9 pre-lowering\nsrc={SRC} sha256={hashlib.sha256(open(SRC,'rb').read()).hexdigest()}\nopt={OPT}\nLD_LIBRARY_PATH={LD}\n")
    v=subprocess.run([OPT,"--version"],capture_output=True,text=True,env=env)
    fh.write(f"opt --version exit={v.returncode}\n{v.stdout}{v.stderr}\n")
    for name,args in variants:
        outp=S+f"/build/probe-{name}.ll"
        os.makedirs(S+"/build",exist_ok=True)
        p=run([OPT]+args+[SRC,"-S","-o",outp])
        exists=os.path.isfile(outp)
        has_resume=False; has_suspend=False
        if exists:
            txt=open(outp).read()
            has_resume=".resume" in txt or "coro.resume" in txt or "coro.destroy" in txt
            has_suspend="llvm.coro.suspend" in txt
        fh.write(f"\n[{name}] argv={[OPT]+args+[SRC,'-S','-o',outp]} exit={p.returncode} out_exists={exists} has_resume_or_destroy={has_resume} has_coro_suspend={has_suspend}\nstdout:\n{p.stdout}\nstderr:\n{p.stderr}\n")
        print(name,p.returncode,exists)
print("log",log)
