#!/usr/bin/env python3
import datetime, hashlib, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step22"
LOGS=STEP+"/logs"; BUILD=STEP+"/build"; IRDIR=STEP+"/ir"
HOME=os.path.expanduser("~")
L=HOME+"/.local/llvm-14/usr/lib/llvm-14"
BIN=L+"/bin"
SYSLIB=HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
LDVAL=L+"/lib:"+SYSLIB
os.makedirs(LOGS,exist_ok=True); os.makedirs(BUILD,exist_ok=True); os.makedirs(IRDIR,exist_ok=True)
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except Exception: return "missing"
def sz(p):
    try: return os.path.getsize(p)
    except Exception: return -1
MASTER=open(LOGS+"/run-step22.log","w")
fails=[]
def w(s):
    MASTER.write(s); 
    if not s.endswith("\n"): MASTER.write("\n")
def rec(label, argv, use_ld=False, timeout=180, out_file=None):
    env=dict(os.environ)
    if use_ld: env["LD_LIBRARY_PATH"]=LDVAL
    else: env.pop("LD_LIBRARY_PATH",None)
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        cp=subprocess.run(argv,capture_output=True,text=True,timeout=timeout,env=env,cwd=WT)
        rc=cp.returncode; so=cp.stdout; se=cp.stderr; to=False
    except FileNotFoundError as e:
        rc="missing"; so=""; se=f"FileNotFoundError: {e}"; to=False
    except subprocess.TimeoutExpired as e:
        rc="timeout"; so=(e.stdout or b"").decode() if isinstance(e.stdout,bytes) else (e.stdout or ""); se=(e.stderr or b"").decode() if isinstance(e.stderr,bytes) else (e.stderr or ""); to=True
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    w(f"[{label}] started={started} ended={ended} argv={argv!r} use_ld={use_ld} exit={rc} timeout={to}")
    if out_file:
        open(out_file,"w").write(so)
        w(f"  stdout-> {out_file} bytes={len(so.encode())} lines={so.count(chr(10))}")
        if se: w(f"  stderr(first2000):\n{se[:2000]}")
    else:
        w(f"  stdout:\n{so[:8000]}")
        if se: w(f"  stderr:\n{se[:8000]}")
    if rc!=0: fails.append((label,rc,argv))
    return rc,so,se,to

w("# Step 22 build/run master log")
w(f"started_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
w(f"worktree={WT} LD_LIBRARY_PATH_for_extracted={LDVAL} L={L}")
# versions / config
lc=os.path.join(BIN,"llvm-config")
for a in [["--version"],["--includedir"],["--libdir"],["--bindir"],["--cxxflags"],["--ldflags"],["--libs","core","support"],["--system-libs"]]:
    rec("llvm-config "+" ".join(a),[lc]+a,True)
for tool in ["opt","llc","llvm-nm","llvm-objdump","llvm-readobj"]:
    rec(tool+" --version",[os.path.join(BIN,tool),"--version"],True)
rec("g++ --version",["/usr/bin/g++","--version"])
rec("gcc --version",["/usr/bin/gcc","--version"])
# build generator
gen_src=STEP+"/src/gen22.cpp"; gen_bin=IRDIR+"/gen22"; ir_out_rel=".pdca/issue-104-105/rv1/step22/ir/sync_kernel.ll"; ir_out=WT+"/"+ir_out_rel
w(f"gen_src={gen_src} sha256={sha(gen_src)} size={sz(gen_src)}")
inc=HOME+"/.local/llvm-14/usr/lib/llvm-14/include"; libdir=L+"/lib"
rec("build gen22",["/usr/bin/g++","-O0","-g0","-I"+inc,"-fno-exceptions","-D_GNU_SOURCE","-D__STDC_CONSTANT_MACROS","-D__STDC_FORMAT_MACROS","-D__STDC_LIMIT_MACROS","-std=c++20","-I",inc,gen_src,"-o",gen_bin,"-L"+libdir,"-lLLVM-14","-Wl,-rpath,"+libdir+":"+SYSLIB])
w(f"gen_bin={gen_bin} sha256={sha(gen_bin)} size={sz(gen_bin)} rpath_baked={libdir}:{SYSLIB} (run LD unset)")
if os.path.exists(gen_bin):
    rec("run gen22 (LD unset, rpath)",[gen_bin,ir_out_rel],False)
w(f"ir={ir_out} sha256={sha(ir_out)} size={sz(ir_out)}")
# ref kernel.c compiled unmodified
ref_src=WT+"/.pdca/issue-62/rv1/gc/kernel.c"; ref_obj=BUILD+"/kernel_ref.o"
w(f"ref_src={ref_src} sha256={sha(ref_src)} size={sz(ref_src)}")
rec("build kernel_ref.c",["/usr/bin/gcc","-O2","-c",ref_src,"-o",ref_obj])
w(f"ref_obj={ref_obj} sha256={sha(ref_obj)} size={sz(ref_obj)}")
TABLE=[(0,1000,20000),(256,1000,10000),(4096,512,2000),(65536,100,300),(1048576,20,60)]
variants={}
for vname,passes,llclevel in [("o0","default<O0>","-O0"),("o2","default<O2>","-O2")]:
    irp=BUILD+f"/{vname}.ll"; objp=BUILD+f"/{vname}.o"
    rec(f"opt {vname}",[os.path.join(BIN,"opt"),f"-passes={passes}","-S",ir_out,"-o",irp],True)
    rec(f"opt verify {vname}",[os.path.join(BIN,"opt"),"-passes=verify","-S",irp,"-o","/dev/null"],True)
    rec(f"llc {vname}",[os.path.join(BIN,"llc"),"-mtriple=x86_64-pc-linux-gnu","-filetype=obj","-relocation-model=pic",llclevel,irp,"-o",objp],True)
    rec(f"llvm-nm -S {vname}",[os.path.join(BIN,"llvm-nm"),"-S",objp],True)
    rec(f"llvm-nm -u {vname}",[os.path.join(BIN,"llvm-nm"),"-u",objp],True)
    rec(f"llvm-objdump -d {vname}",[os.path.join(BIN,"llvm-objdump"),"-d",objp],True)
    rec(f"llvm-readobj --file-headers {vname}",[os.path.join(BIN,"llvm-readobj"),"--file-headers",objp],True)
    w(f"variant {vname}: ir={irp} sha256={sha(irp)} size={sz(irp)} obj={objp} sha256={sha(objp)} size={sz(objp)} llc_level={llclevel} passes={passes}")
    variants[vname]=objp
# build hosts per variant
host_src=STEP+"/src/host22.cpp"
w(f"host_src={host_src} sha256={sha(host_src)} size={sz(host_src)}")
for vname in ["o0","o2"]:
    hv=BUILD+f"/host_verify_{vname}"; ht=BUILD+f"/host_timing_{vname}"
    rec(f"build host_verify {vname}",["/usr/bin/g++","-O2","-g0","-std=c++20",host_src,variants[vname],ref_obj,"-o",hv])
    rec(f"build host_timing {vname}",["/usr/bin/g++","-O2","-g0","-std=c++20","-DSTEP22_PROVIDE_STAMP",host_src,variants[vname],"-o",ht])
    w(f"host_verify_{vname} sha256={sha(hv)} size={sz(hv)} host_timing_{vname} sha256={sha(ht)} size={sz(ht)}")
# verify runs
for vname in ["o0","o2"]:
    hv=BUILD+f"/host_verify_{vname}"
    rec(f"run verify {vname}",[hv,"verify"],False,timeout=120,out_file=LOGS+f"/verify-{vname}.log")
# refchain runs (o0 verify binary's refchain uses kernel_ref.o batch; identical ref for both)
for (n,warm,meas) in TABLE:
    hv=BUILD+"/host_verify_o0"
    rec(f"run refchain n={n} batches={meas}",[hv,"refchain",str(n),str(meas)],False,timeout=300,out_file=LOGS+f"/refchain-n{n}.log")
# timing runs: 3 process runs per variant/size
for runidx in [1,2,3]:
    for vname in ["o0","o2"]:
        ht=BUILD+f"/host_timing_{vname}"
        for (n,warm,meas) in TABLE:
            out=LOGS+f"/timing-{vname}-run{runidx:03d}-n{n}.log"
            rec(f"timing {vname} run{runidx:03d} n={n}",[ht,"timing",str(n),str(warm),str(meas)],False,timeout=300,out_file=out)
w(f"ended_utc={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
w(f"FAILURES={fails}")
w("RESULT=" + ("PASS" if not fails else "FAIL"))
MASTER.close()
print("fails=",fails)
print("master=",LOGS+"/run-step22.log","sha256=",sha(LOGS+"/run-step22.log"))
sys.exit(0 if not fails else 3)
