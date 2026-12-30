#!/usr/bin/env python3
"""Step 9 candidate-bound semantic verification (in place, no rerun of gen).
Checks source/IR/log assertions for 104-LLVM-IR-1..3 and writes
logs/verify-step9.log. Exit 0 iff every assertion passes."""
import hashlib, os, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S9=WT+"/.pdca/issue-104-105/rv1/step9"
def read(p): return open(p).read()
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
checks=[]
def ck(name,cond,detail=""):
    checks.append((name,bool(cond),detail)); return cond
gen=read(S9+"/src/gen.cpp"); pre=read(S9+"/ir/pre-lowering.ll"); post=read(S9+"/ir/post-lowering.ll")
pre6=read(S9+"/ir/run-006/pre-lowering.ll"); post6=read(S9+"/ir/run-006/post-lowering.ll")
# source assertions (strip comments crudely for forbidden tokens in code lines)
code="\n".join(ln for ln in gen.splitlines() if not ln.strip().startswith("//"))
ck("IRBuilder_used","IRBuilder<>" in gen and "CreateCall" in gen)
ck("no_cpp_coroutine_keywords", all(w not in code for w in ("co_await","co_yield","co_return")))
ck("verifyModule_twice", gen.count("verifyModule(M")==2, str(gen.count("verifyModule(M")))
ck("coro_passes_legacy", all(w in gen for w in ("createCoroEarlyLegacyPass","createCoroSplitLegacyPass","createCoroElideLegacyPass","createCoroCleanupLegacyPass")))
ck("plain_begin_free_names", 'setName("llvm.coro.begin")' in gen and 'setName("llvm.coro.free")' in gen)
ck("no_libuv_in_gen_code", "uv_" not in code and "libuv" not in code.lower())
ck("adapter_decls_in_gen", all(w in gen for w in ("adapter_submit_read","adapter_cleanup_request_once","adapter_outcome_tag","adapter_copied_first_byte","adapter_store_result_valid")))
# pre IR
for tok in ("@llvm.coro.id","@llvm.coro.alloc","@llvm.coro.begin","@llvm.coro.save","@llvm.coro.suspend","@llvm.coro.resume","@llvm.coro.destroy","@llvm.coro.done","@llvm.coro.free","@llvm.coro.end","@llvm.coro.size.i32"):
    ck(f"pre_has_{tok}", tok in pre)
ck("pre_presplit_attr",'"coroutine.presplit"' in pre)
ip_exp=pre.find("%expected = add"); ip_save=pre.find("%save = call"); ip_sub=pre.find("call i32 @adapter_submit_read"); ip_susp=pre.find("call i8 @llvm.coro.suspend(token %save")
ck("pre_expected_before_save_submit_suspend", -1<ip_exp<ip_save<ip_sub<ip_susp, f"{ip_exp},{ip_save},{ip_sub},{ip_susp}")
ck("pre_trunc_expected_after_resume_block", pre.find("%expected.byte = trunc i32 %expected")>pre.find("resume.after_suspend:"))
ck("pre_two_suspends", pre.count("call i8 @llvm.coro.suspend(token")==2, str(pre.count("call i8 @llvm.coro.suspend(token")))
ck("pre_submit_rejected_branch", "submit.rejected" in pre and "@adapter_cleanup_request_once" in pre and "@adapter_publish_submit_rejected" in pre)
# post IR
ck("post_frame_type","%suspend_read.Frame = type {" in post)
ck("post_resumers_const","@suspend_read.resumers" in post and "@suspend_read.resume" in post and "@suspend_read.destroy" in post and "@suspend_read.cleanup" in post)
for fn in ("@suspend_read.resume(","@suspend_read.destroy(","@suspend_read.cleanup("):
    ck(f"post_def_{fn}", f"define internal fastcc void {fn}" in post)
ck("post_no_presplit_on_ramp", "define i8* @suspend_read(i32 %0, i8* %1, i8* %2) {" in post)
ck("post_ramp_malloc40", "%size.ext = zext i32 40 to i64" in post and "call i8* @malloc(i64 %size.ext)" in post)
ck("post_seed_spill_slot4", "store i32 %0, i32* %.spill.addr" in post)
ck("post_resume_reload_rematerialize", post.count("%expected5 = add i32 %.reload, 41")>=2, str(post.count("%expected5 = add i32 %.reload, 41")))
ck("post_resume_trunc_expected5", "%expected.byte = trunc i32 %expected5 to i8" in post)
ck("post_dynfree_calls", post.count("call void @free(i8* %vFrame)")>=2, str(post.count("call void @free(i8* %vFrame)")))
ck("post_done_lowered_load_null", "define i1 @adapter_coro_done" in post and post.split("@adapter_coro_done")[1].split("define")[0].count("load i8*")>=1)
ck("post_resume_destroy_indirect", post.count("call fastcc void %")>=2)
ck("pre_post_differ", pre!=post)
ck("run006_ir_identical", pre==pre6 and post==post6)
# logs
for run in ("005","006"):
    lg=read(f"{S9}/logs/run-step9-run-{run}.log")
    ck(f"run{run}_pass_markers", f"run_id=step9-run-{run}" in lg and "RESULT=PASS" in lg and "build_exit=0" in lg and "generator_exit=0" in lg)
    ck(f"run{run}_ir_hashes_bound", sha(S9+"/ir/pre-lowering.ll") in lg and sha(S9+"/ir/post-lowering.ll") in lg)
for probe in ("probe-optverify-pre.log","probe-optverify-post.log","compat-step9.log","task-start-compat-step9.log"):
    lg=read(S9+"/logs/"+probe)
    ck(f"log_{probe}_pass", ("exit=0" in lg if "optverify" in probe else "COMPAT_RESULT=PASS" in lg))
# failed/no-split probe preserved
lg4=read(S9+"/logs/run-step9-run-004.log")
ck("run004_nosplit_probe_preserved", "RESULT=PASS" in lg4 and ".p0i8" not in lg4)  # log header has no IR; nosplit evidence is in its post file checked below
p4=read(S9+"/probes/run-004/post-lowering.ll")
ck("run004_post_still_presplit", '"coroutine.presplit"' in p4 and "@llvm.coro.suspend(token %save" in p4 and "@suspend_read.resume" not in p4)
v1p=read(S9+"/logs/probe-v1plain.log")
ck("probe_v1plain_pass", "RESULT=PASS" in v1p)
ok=all(c for _,c,_ in checks)
passed=sum(1 for _,c,_ in checks if c)
with open(S9+"/logs/verify-step9.log","w") as fh:
    fh.write("# Step 9 candidate-bound verification\n")
    fh.write(f"gen_sha256={sha(S9+'/src/gen.cpp')}\npre_sha256={sha(S9+'/ir/pre-lowering.ll')}\npost_sha256={sha(S9+'/ir/post-lowering.ll')}\n")
    for name,cond,detail in checks:
        fh.write(f"{'PASS' if cond else 'FAIL'} {name} {detail}\n")
    fh.write(f"checks_passed={passed}/{len(checks)}\nVERIFY_RESULT={'PASS' if ok else 'FAIL'}\n")
print(f"verify_exit={0 if ok else 1} passed={passed}/{len(checks)} pre={sha(S9+'/ir/pre-lowering.ll')[:12]} post={sha(S9+'/ir/post-lowering.ll')[:12]}")
sys.exit(0 if ok else 1)
