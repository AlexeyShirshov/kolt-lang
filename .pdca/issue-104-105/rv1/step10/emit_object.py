#!/usr/bin/env python3
"""Step 10 run recorder: emit a native relocatable object from the accepted
Step 9 post-lowering IR with the pinned user-local LLVM 14 kit, then inspect
the actual object with kit tools. No linking, no execution of the object.
Usage: emit_object.py <run_id> <output_o_rel_to_WT> <log_path_rel_to_WT>
Exit 0 iff input hash matches the accepted IR, llc exit 0, object is a
non-empty ELF, and every inspection tool exits 0."""
import datetime, hashlib, os, platform, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
HOME=os.path.expanduser("~")
L=HOME+"/.local/llvm-14/usr/lib/llvm-14"
BIN=L+"/bin"
LD=L+"/lib:"+HOME+"/.local/llvm-14/usr/lib/x86_64-linux-gnu"
INPUT=".pdca/issue-104-105/rv1/step9/ir/post-lowering.ll"
EXPECTED_IR_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
TRIPLE="x86_64-pc-linux-gnu"
def sha(p):
    try: return hashlib.sha256(open(p,"rb").read()).hexdigest()
    except FileNotFoundError: return "MISSING"
def sz(p):
    try: return os.path.getsize(p)
    except FileNotFoundError: return -1
def run(argv, timeout=120):
    env=dict(os.environ); env["LD_LIBRARY_PATH"]=LD
    p=subprocess.run(argv,cwd=WT,capture_output=True,text=True,env=env,timeout=timeout)
    return p.returncode,p.stdout,p.stderr
def main():
    if len(sys.argv)!=4:
        print("usage: emit_object.py <run_id> <output_o_rel> <log_path_rel>"); return 2
    run_id,out_rel,log_rel=sys.argv[1:4]
    in_abs=WT+"/"+INPUT; out_abs=WT+"/"+out_rel; log_abs=WT+"/"+log_rel
    os.makedirs(os.path.dirname(out_abs),exist_ok=True)
    os.makedirs(os.path.dirname(log_abs),exist_ok=True)
    started=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    records=[]
    def rec(label,argv,timeout=120):
        rc,out,err=run(argv,timeout); records.append((label,argv,rc,out,err)); return rc,out,err
    rc_cfg,cfg_ver,_=rec("llvm-config --version",[BIN+"/llvm-config","--version"],60)
    rc_llcver,llc_ver,_=rec("llc --version",[BIN+"/llc","--version"],60)
    rc_uname,uname_out,_=rec("uname -m", ["/bin/uname","-m"],60)
    ir_sha=sha(in_abs); ir_size=sz(in_abs)
    ir_text=open(in_abs).read() if os.path.exists(in_abs) else ""
    triple_line=[ln for ln in ir_text.splitlines() if ln.startswith("target triple")]
    input_ok=(ir_sha==EXPECTED_IR_SHA)
    emit_rc="not-run"; emit_out=""; emit_err=""
    inspect_results={}
    if input_ok:
        argv=[BIN+"/llc","-mtriple="+TRIPLE,"-filetype=obj","-relocation-model=pic","-O0",INPUT,"-o",out_rel]
        emit_rc,emit_out,emit_err=run(argv,180)
        records.append((f"llc emit {run_id}",argv,emit_rc,emit_out,emit_err))
    else:
        records.append((f"llc emit {run_id} SKIPPED input hash mismatch",[],"not-run","",""))
    if emit_rc==0 and os.path.exists(out_abs):
        for label,argv in [
            ("llvm-nm -g --defined-only",[BIN+"/llvm-nm","-g","--defined-only",out_rel]),
            ("llvm-nm -u (undefined only)",[BIN+"/llvm-nm","-u",out_rel]),
            ("llvm-nm -S (all symbols with sizes)",[BIN+"/llvm-nm","-S",out_rel]),
            ("llvm-readobj --file-headers",[BIN+"/llvm-readobj","--file-headers",out_rel]),
            ("llvm-readobj --sections",[BIN+"/llvm-readobj","--sections",out_rel]),
            ("llvm-readobj --symbols",[BIN+"/llvm-readobj","--symbols",out_rel]),
            ("llvm-readobj --relocations",[BIN+"/llvm-readobj","--relocations",out_rel]),
            ("llvm-objdump -d (disassembly)",[BIN+"/llvm-objdump","-d",out_rel]),
            ("llvm-size",[BIN+"/llvm-size",out_rel]),
        ]:
            rc,out,err=rec(label,argv,60); inspect_results[label]=rc
    ended=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    elf_magic=False
    if os.path.exists(out_abs):
        with open(out_abs,"rb") as fh: elf_magic=fh.read(4)==b"\x7fELF"
    ok=(input_ok and rc_cfg==0 and cfg_ver.strip()=="14.0.0" and emit_rc==0 and elf_magic
        and sz(out_abs)>0 and inspect_results and all(v==0 for v in inspect_results.values()))
    with open(log_abs,"w") as fh:
        fh.write(f"# step10 native object emission run {run_id}\n")
        fh.write(f"run_id={run_id}\nstarted_utc={started}\nended_utc={ended}\n")
        fh.write(f"worktree={WT}\nplatform_machine={platform.machine()} uname_m={uname_out.strip()!r}\n")
        fh.write(f"input_ir={INPUT} sha256={ir_sha} size={ir_size} expected_sha256={EXPECTED_IR_SHA} match={input_ok}\n")
        fh.write(f"input_target_triple_line={triple_line!r}\nemit_mtriple={TRIPLE}\n")
        fh.write(f"output_object={out_rel} sha256={sha(out_abs)} size={sz(out_abs)} elf_magic={elf_magic}\n")
        fh.write(f"llvm_config={BIN+'/llvm-config'} version={cfg_ver.strip()!r} (exit {rc_cfg})\n")
        fh.write(f"llc={BIN+'/llc'} version_first_line={(llc_ver.splitlines()[0] if llc_ver else '')!r} (exit {rc_llcver})\n")
        fh.write(f"LD_LIBRARY_PATH_for_extracted_tools={LD}\n")
        fh.write("note: no linking performed; no execution of the emitted object; tools are absolute pinned-kit paths (no PATH llvm-config/llc)\n")
        fh.write(f"llc_exit={emit_rc}\ninspection_exits={inspect_results!r}\n")
        fh.write(f"RESULT={'PASS' if ok else 'FAIL'}\n")
        fh.write("--- command records ---\n")
        for label,argv,rc,out,err in records:
            fh.write(f"\n[{label}] argv={argv!r} -> exit {rc}\nstdout:\n"+(out if out else "(empty)\n"))
            if err: fh.write("stderr:\n"+err)
    print(f"run={run_id} input_ok={input_ok} llc_exit={emit_rc} ok={ok} out_sha={sha(out_abs)[:12]} out_size={sz(out_abs)} log={log_rel}")
    return 0 if ok else 1
if __name__=="__main__":
    sys.exit(main())
