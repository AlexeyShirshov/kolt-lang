#!/usr/bin/env python3
"""Step 9 run recorder: build+run the IRBuilder generator with the pinned
user-local LLVM 14 kit (absolute paths, no PATH llvm-config, no sudo).
Usage: run_gen.py <run_id> <gen.cpp> <out_dir> <log_path>
Exit 0 iff build exit 0 and generator exit 0 and both VERIFY markers present.
Binary is placed in <out_dir>/gen (overwritten per run; logs+IR persist).
"""
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
HOME=os.path.expanduser("~")
L=HOME+"/.local/llvm-14/usr/lib/llvm-14"
LLVM_CONFIG=L+"/bin/llvm-config"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
GXX="/usr/bin/g++"

def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1

def run(argv, env_extra=None, timeout=120):
    env=dict(os.environ)
    if env_extra: env.update(env_extra)
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env,timeout=timeout)
    return p.returncode,p.stdout,p.stderr

def main():
    if len(sys.argv)!=5:
        print("usage: run_gen.py <run_id> <gen.cpp> <out_dir> <log_path>"); return 2
    run_id,src,out_dir,log_path=sys.argv[1:5]
    os.makedirs(out_dir,exist_ok=True)
    logdir=os.path.dirname(WT+"/"+log_path)
    os.makedirs(logdir,exist_ok=True)
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    records=[]
    # llvm-config queries (extracted tool needs LD_LIBRARY_PATH)
    cfg={}
    for flag in ("--version","--includedir","--libdir","--bindir"):
        rc,out,err=run([LLVM_CONFIG,flag],{"LD_LIBRARY_PATH":LD})
        records.append((f"llvm-config {flag}",[LLVM_CONFIG,flag],rc,out,err))
        cfg[flag]=out.strip()
    rc_cxx,cxxflags,_=run([LLVM_CONFIG,"--cxxflags"],{"LD_LIBRARY_PATH":LD})
    rc_ld,ldflags,_=run([LLVM_CONFIG,"--ldflags"],{"LD_LIBRARY_PATH":LD})
    rc_libs,libs,_=run([LLVM_CONFIG,"--libs","core","coroutines","support"],{"LD_LIBRARY_PATH":LD})
    rc_sys,syslibs,_=run([LLVM_CONFIG,"--system-libs"],{"LD_LIBRARY_PATH":LD})
    records += [("llvm-config --cxxflags",[LLVM_CONFIG,"--cxxflags"],rc_cxx,cxxflags,""),
                ("llvm-config --ldflags",[LLVM_CONFIG,"--ldflags"],rc_ld,ldflags,""),
                ("llvm-config --libs core coroutines support",[LLVM_CONFIG,"--libs","core","coroutines","support"],rc_libs,libs,""),
                ("llvm-config --system-libs",[LLVM_CONFIG,"--system-libs"],rc_sys,syslibs,"")]
    rc_ver,gxxver,_=run([GXX,"--version"])
    records.append(("g++ --version",[GXX,"--version"],rc_ver,gxxver,""))
    pre=out_dir+"/pre-lowering.ll"; post=out_dir+"/post-lowering.ll"; binary=out_dir+"/gen"
    rpath=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
    cxxflags_filt=[f for f in cxxflags.split() if not f.startswith("-std=")]
    build_argv=[GXX,"-O0","-g0"]+cxxflags_filt+["-std=c++20","-I",cfg.get("--includedir","")]+[src,"-o",binary]+ldflags.split()+libs.split()+syslibs.split()+["-Wl,-rpath,"+rpath]
    build_rc,build_out,build_err=run(build_argv,timeout=300)
    records.append((f"build {run_id}",build_argv,build_rc,build_out,build_err))
    gen_rc="not-run"; gen_out=""; gen_err=""
    if build_rc==0:
        env=dict(os.environ); env.pop("LD_LIBRARY_PATH",None)  # prove baked rpath
        argv=[WT+"/"+binary, out_dir+"/pre-lowering.ll", out_dir+"/post-lowering.ll"]
        p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env,timeout=60)
        gen_rc,gen_out,gen_err=p.returncode,p.stdout,p.stderr
        records.append((f"run generator {run_id} (LD_LIBRARY_PATH unset, rpath baked)",argv,gen_rc,gen_out,gen_err))
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ok=(build_rc==0 and gen_rc==0 and "VERIFY_PRE_OK" in gen_out and "VERIFY_POST_OK" in gen_out
        and cfg.get("--version")=="14.0.0")
    with open(WT+"/"+log_path,"w") as fh:
        fh.write(f"# step9 generator run {run_id}\n")
        fh.write(f"run_id={run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"src={src} sha256={sha(WT+'/'+src)}\n")
        fh.write(f"binary={binary} sha256={sha(WT+'/'+binary)} size={sz(WT+'/'+binary)}\n")
        fh.write(f"pre_ir={pre} sha256={sha(WT+'/'+pre)} size={sz(WT+'/'+pre)}\n")
        fh.write(f"post_ir={post} sha256={sha(WT+'/'+post)} size={sz(WT+'/'+post)}\n")
        fh.write(f"llvm_config={LLVM_CONFIG} version={cfg.get('--version')} includedir={cfg.get('--includedir')} libdir={cfg.get('--libdir')}\n")
        fh.write(f"LD_LIBRARY_PATH_for_extracted_tools={LD}\n")
        fh.write(f"generator_binary_rpath_baked={rpath} (run with LD_LIBRARY_PATH unset)\n")
        fh.write(f"gxx={GXX} version_line={gxxver.splitlines()[0] if gxxver else ''!r}\n")
        fh.write(f"build_exit={build_rc}\ngenerator_exit={gen_rc}\n")
        fh.write(f"VERIFY_PRE_OK_present={'VERIFY_PRE_OK' in gen_out}\nVERIFY_POST_OK_present={'VERIFY_POST_OK' in gen_out}\n")
        fh.write(f"RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("--- command records ---\n")
        for label,argv,rc,out,err in records:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(out if out else "(empty)\n"))
            if err: fh.write("stderr:\n"+err)
    print(f"run={run_id} build_exit={build_rc} generator_exit={gen_rc} ok={ok} "
          f"pre_sha={sha(WT+'/'+pre)[:12]} post_sha={sha(WT+'/'+post)[:12]} log={log_path}")
    return 0 if ok else 1

if __name__=="__main__":
    sys.exit(main())
