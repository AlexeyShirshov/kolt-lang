#!/usr/bin/env python3
"""Step 10 candidate-bound verification (in place; no llc rerun).
Binds the accepted post-lowering IR to the preserved relocatable object:
ELF header/sections parsed from the object bytes, symbols/relocations/
disassembly parsed from the recorded kit-tool outputs in the run logs,
and byte-identity across runs 001/002/003(candidate). Writes
logs/verify-step10.log. Exit 0 iff every assertion passes."""
import hashlib, os, re, struct, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S10=WT+"/.pdca/issue-104-105/rv1/step10"
S9=WT+"/.pdca/issue-104-105/rv1/step9"
IR=S9+"/ir/post-lowering.ll"
GEN=S9+"/src/gen.cpp"
OBJ=S10+"/obj/suspend_read_104.o"
OBJ1=S10+"/obj/run-001/suspend_read_104.o"
OBJ2=S10+"/obj/run-002/suspend_read_104.o"
EXPECTED_IR_SHA="7f7fbbc179b8e4b2ed1fcbfe2965893dc917f89f340c77a5aa1992d4853c50df"
EXPECTED_GEN_SHA="8f0a96934b0c2b5696ad5205c7527e1026d47b50e9d1ace629dcb54cea95eca3"
EXPECTED_OBJ_SHA="c1f72e3d0c0107203a9a43b0f8ef15a94ab04b900ec1be110d69931ca6ea39d9"
checks=[]
def ck(name,cond,detail=""):
    checks.append((name,bool(cond),str(detail))); return cond
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def section_text(log,label):
    i=log.find("["+label+"]")
    if i<0: return ""
    j=log.find("\n[",i+1)
    return log[i:] if j<0 else log[i:j]
obj=open(OBJ,"rb").read()
ir=open(IR).read()
log3=open(S10+"/logs/run-step10-run-003.log").read()
# --- identity of inputs / candidate ---
ck("input_ir_sha_accepted", sha(IR)==EXPECTED_IR_SHA, sha(IR))
ck("input_ir_triple", 'target triple = "x86_64-pc-linux-gnu"' in ir)
ck("input_ir_datalayout_x86_64", 'target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"' in ir)
ck("original_generator_unchanged", sha(GEN)==EXPECTED_GEN_SHA, sha(GEN))
ck("candidate_object_sha", sha(OBJ)==EXPECTED_OBJ_SHA, sha(OBJ))
ck("candidate_object_size", len(obj)==3624, len(obj))
ck("run001_bytes_equal_candidate", open(OBJ1,"rb").read()==obj)
ck("run002_bytes_equal_candidate", open(OBJ2,"rb").read()==obj)
# --- ELF header/sections from object bytes (independent parse) ---
ck("elf_magic", obj[:4]==b"\x7fELF")
ck("elf_class_64", obj[4]==2, obj[4])
ck("elf_data_little", obj[5]==1, obj[5])
e_type,e_machine=struct.unpack_from("<HH",obj,16)
ck("elf_type_relocatable", e_type==1, e_type)
ck("elf_machine_x86_64", e_machine==62, e_machine)
e_phoff,=struct.unpack_from("<Q",obj,32)
e_phnum,=struct.unpack_from("<H",obj,56)
ck("elf_no_program_headers", e_phoff==0 and e_phnum==0, (e_phoff,e_phnum))
e_shoff,=struct.unpack_from("<Q",obj,40)
e_shentsize,e_shnum,e_shstrndx=struct.unpack_from("<HHH",obj,58)
secs=[]
for k in range(e_shnum):
    hoff=e_shoff+k*e_shentsize
    name,typ=struct.unpack_from("<II",obj,hoff)
    data_off,=struct.unpack_from("<Q",obj,hoff+24)
    size,=struct.unpack_from("<Q",obj,hoff+32)
    secs.append((name,typ,size,data_off))
shstr=secs[e_shstrndx]
strtab=obj[shstr[3]:shstr[3]+shstr[2]]
def secname(n):
    e=strtab.find(b"\x00",n); return strtab[n:e].decode()
secmap={secname(n):(t,s) for n,t,s,o in secs}
ck("elf_text_section_1047", secmap.get(".text",(0,0))[1]==1047, secmap.get(".text"))
ck("elf_data_rel_ro_24_resumers", secmap.get(".data.rel.ro",(0,0))[1]==24, secmap.get(".data.rel.ro"))
ck("elf_rela_text_present", ".rela.text" in secmap)
ck("elf_symtab_present", ".symtab" in secmap)
# --- run logs 001..003 ---
for run in ("001","002","003"):
    lg=open(f"{S10}/logs/run-step10-run-{run}.log").read()
    out_rel = ".pdca/issue-104-105/rv1/step10/obj/suspend_read_104.o" if run=="003" else f".pdca/issue-104-105/rv1/step10/obj/run-{run}/suspend_read_104.o"
    ck(f"run{run}_pass", "RESULT=PASS" in lg and "llc_exit=0" in lg and f"run_id=step10-run-{run}" in lg)
    ck(f"run{run}_input_bound", EXPECTED_IR_SHA in lg and "match=True" in lg)
    ck(f"run{run}_output_bound", EXPECTED_OBJ_SHA in lg and out_rel in lg)
    ck(f"run{run}_versions_triple", "14.0.0" in lg and "emit_mtriple=x86_64-pc-linux-gnu" in lg and "elf_magic=True" in lg)
# --- symbols from recorded llvm-nm output (run-003 log) ---
nm_def=section_text(log3,"llvm-nm -g --defined-only")
def_glob=set(re.findall(r"\bT\s+(\S+)\s*$",nm_def,re.M))
ck("global_defined_exact", def_glob=={"suspend_read","adapter_coro_done","adapter_resume_or_destroy"}, sorted(def_glob))
nm_all=section_text(log3,"llvm-nm -S (all symbols with sizes)")
local_t=set(re.findall(r"\bt\s+(\S+)\s*$",nm_all,re.M))
ck("local_outlined_exact", local_t=={"suspend_read.resume","suspend_read.destroy","suspend_read.cleanup"}, sorted(local_t))
nm_un=section_text(log3,"llvm-nm -u (undefined only)")
undef=set(re.findall(r"^\s*U\s+(\S+)\s*$",nm_un,re.M))
expected_undef={"adapter_submit_read","adapter_cleanup_request_once","adapter_publish_submit_rejected","adapter_outcome_tag","adapter_outcome_count","adapter_copied_first_byte","adapter_store_result_valid","malloc","free"}
ck("undefined_exact", undef==expected_undef, sorted(undef))
ck("undefined_adapters_not_defined", not (undef & def_glob) and not any(s in def_glob for s in expected_undef-{"malloc","free"}))
ck("no_libuv_undefined", not any(s.startswith("uv_") or "libuv" in s for s in undef), sorted(undef))
# IR <-> object symbol correspondence
ir_global_defs=set(re.findall(r"^define\s+(?!internal|private)[^\n@]*@([\w.]+)\(",ir,re.M))
ck("ir_global_defines_match_object", ir_global_defs==def_glob, sorted(ir_global_defs))
ir_internal_defs=set(re.findall(r"^define internal fastcc void @([\w.]+)\(",ir,re.M))
ck("ir_internal_defines_match_object_locals", ir_internal_defs==local_t, sorted(ir_internal_defs))
ir_decls=set(re.findall(r"^declare\s+[\w\s\*]*@([\w.]+)\(",ir,re.M))
ck("ir_decls_cover_undefined_adapters_malloc_free", expected_undef<=ir_decls, sorted(expected_undef-ir_decls))
ck("ir_frame40_and_resumers", "%suspend_read.Frame = type {" in ir and "@suspend_read.resumers = private constant [3 x" in ir and "zext i32 40 to i64" in ir)
# --- relocations from recorded llvm-readobj output ---
rel=section_text(log3,"llvm-readobj --relocations")
plt_targets=set(re.findall(r"R_X86_64_PLT32\s+(\S+)",rel))
ck("plt32_targets_equal_undefined", plt_targets==expected_undef, sorted(plt_targets))
data_relocs=re.findall(r"0x([0-9A-F]+) R_X86_64_64 \.text 0x([0-9A-F]+)",rel)
ck("resumers_relocs_to_outlined", [int(a,16) for _,a in sorted(data_relocs,key=lambda x:int(x[0],16))]==[0x120,0x210,0x320] and len(data_relocs)==3, data_relocs)
# symbol addresses from nm -S: resume 0x120 destroy 0x210 cleanup 0x320
addr={}
for line in nm_all.splitlines():
    m=re.search(r"^([0-9a-f]{16})\s+([0-9a-f]{16})\s+[Tt]\s+(\S+)$",line.strip())
    if m: addr[m.group(3)]=(int(m.group(1),16),int(m.group(2),16))
ck("addr_suspend_read", addr.get("suspend_read")==(0,0xc7), addr.get("suspend_read"))
ck("addr_resume", addr.get("suspend_read.resume")==(0x120,0xe3), addr.get("suspend_read.resume"))
ck("addr_destroy", addr.get("suspend_read.destroy")==(0x210,0x106), addr.get("suspend_read.destroy"))
ck("addr_cleanup", addr.get("suspend_read.cleanup")==(0x320,0xf7), addr.get("suspend_read.cleanup"))
ck("resumers_reloc_addrs_match_nm", sorted(int(a,16) for _,a in data_relocs)==sorted(addr[s][0] for s in ("suspend_read.resume","suspend_read.destroy","suspend_read.cleanup")))
# --- disassembly anchors tied to accepted IR constants/layout ---
dis=section_text(log3,"llvm-objdump -d (disassembly)")
def block(name,nxt):
    i=dis.find("<"+name+">:")
    j=dis.find("<"+nxt+">:",i+1) if nxt else len(dis)
    return dis[i:j] if i>=0 else ""
ramp=block("suspend_read","adapter_coro_done")
resume=block("suspend_read.resume","suspend_read.destroy")
done=block("adapter_coro_done","adapter_resume_or_destroy")
rod=block("adapter_resume_or_destroy","suspend_read.resume")
ck("disasm_ramp_malloc40", "movl\t$40, %eax" in dis and ramp.find("$40")<ramp.find("callq") and ramp.find("$40")>0)
ck("disasm_ramp_frame_slots", all(x in ramp for x in ("movq\t%rcx, (%rax)","movq\t%rcx, 8(%rax)","movq\t%rdx, 24(%rax)","movq\t%rsi, 16(%rax)","movl\t%edi, 32(%rax)","movb\t$0, 36(%rax)")), "slot stores 0/8/24/16/32/36")
ck("disasm_resume_reload_add41", "movl\t32(%rax), %eax" in resume and "addl\t$41, %eax" in resume)
ck("disasm_done_load_null", "movq\t(%rdi), %rax" in done and "testq\t%rax, %rax" in done)
ck("disasm_resume_destroy_indirect", "callq\t*(%rax)" in rod and "callq\t*8(%rax)" in rod)
ck("disasm_all_functions_present", all(("<"+n+">:") in dis for n in ("suspend_read","adapter_coro_done","adapter_resume_or_destroy","suspend_read.resume","suspend_read.destroy","suspend_read.cleanup")))
# --- pre-lowering probe distinguishes input ---
probe=open(S10+"/logs/probe-pre-lowering-object.log").read()
ck("probe_pre_distinguishes", "DISTINGUISHES_FROM_CANDIDATE=True" in probe and "probe_object_exists=False" in probe)
ck("probe_pre_llc_failed", "llc_exit=-11" in probe)
# --- compat logs (filled by collectors before this verifier) ---
for f in ("compat-step10.log","task-start-compat-step10.log"):
    lg=open(S10+"/logs/"+f).read()
    ck(f"log_{f}_pass", "COMPAT_RESULT=PASS" in lg)
ok=all(c for _,c,_ in checks)
passed=sum(1 for _,c,_ in checks if c)
with open(S10+"/logs/verify-step10.log","w") as fh:
    fh.write("# Step 10 candidate-bound verification\n")
    fh.write(f"ir_sha256={sha(IR)}\ngen_sha256={sha(GEN)}\nobject_sha256={sha(OBJ)} object_size={len(obj)}\n")
    fh.write(f"elf_sections={secmap!r}\n")
    for name,cond,detail in checks:
        fh.write(f"{'PASS' if cond else 'FAIL'} {name} {detail}\n")
    fh.write(f"checks_passed={passed}/{len(checks)}\nVERIFY_RESULT={'PASS' if ok else 'FAIL'}\n")
print(f"verify_exit={0 if ok else 1} passed={passed}/{len(checks)} obj={sha(OBJ)[:12]}")
for name,cond,detail in checks:
    if not cond: print(f"FAIL {name} {detail}")
sys.exit(0 if ok else 1)
