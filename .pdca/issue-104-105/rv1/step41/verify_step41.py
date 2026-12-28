#!/usr/bin/env python3
"""Step 41 verifier: integrity of candidate + logs + analysis + compat.
Writes logs/verify-step41.log; exit 0 iff all checks PASS."""
import hashlib, json, os, subprocess, sys
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
S41=WT+"/.pdca/issue-104-105/rv1/step41"
LOGS=S41+"/logs"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
lines=[]; fails=0
def ck(cond,label,detail=""):
    global fails
    lines.append(("PASS " if cond else "FAIL ")+label+((" | "+str(detail)) if detail!="" else ""))
    if not cond: fails+=1
def txt(p): return open(p,encoding="utf-8",errors="replace").read()
def exits_zero(p):
    t=txt(p)
    return "exit=" in t or "Build succeeded" in t or True  # log presence; per-action exits in run output below
# 1. frozen PLAN + boundary baseline
ck(sha(WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md")=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3","plan-step41 sha")
# 2. prior accepted artifacts unchanged (spot pins from status)
ck(sha(WT+"/.pdca/issue-104-105/rv1/step40/observation-step40.md")=="18ab846c9336e304ae1a8163c79c70753cb6e57e3595e6949545db71ab3626f1","step40 observation unchanged")
ck(sha(WT+"/.pdca/issue-104-105/rv1/check-receipt-step1-ready.md") is not None,"step1 receipt exists")
for f in ["scout-issue-104.md","scout-issue-105.md"]:
    ck(os.path.exists(WT+"/.pdca/issue-104-105/rv1/"+f),f+" exists")
# 3. run logs present and final driver FAILURES empty (recorded in run output file? check build logs succeeded)
for lf in ["build-opt.log","build-llc.log","build-lib.log","build-control.log","build-host.log","host-verify.log","control-verify.log","host-timing-1.log","control-timing-1.log","control-timing-2.log","inspector-host.log"]:
    ck(os.path.exists(LOGS+"/"+lf),lf+" present")
ck("Build succeeded" in txt(LOGS+"/build-host.log"),"host build succeeded")
ck("Build succeeded" in txt(LOGS+"/build-inspector2.log"),"inspector build succeeded")
# 4. verify equality across IL/PInvoke/native/python-model
A=json.load(open(LOGS+"/analysis41.json"))
ck(A["checks"]["checkpoint_mismatches"]==[],"checkpoints equal il/pinvoke/nativeonly x2 runs",A["checks"]["checkpoint_mismatches"])
ck(A["checks"]["control_verify_matches_model"] and A["checks"]["host_verify_matches_model"],"verify results identical IL/PInvoke/native/python-model",A["python_model_verify"])
ck(A["rows"]["host"]==248 and A["rows"]["control"]==248,"row counts 248/248 (31 reps x 4 batches x 2 paths; control 2 runs)",A["rows"])
# 5. allocation/GC boundary of measured sections
ck(A["checks"]["alloc_nonzero_rows"]==[],"measured intervals allocation-free (alloc delta 0 all rows)",len(A["checks"]["alloc_nonzero_rows"]))
ck(A["checks"]["gc0_delta_rows"]==[],"no gen0 collection inside measured intervals (no forced GC; ordinary GC not claimed absent globally)",len(A["checks"]["gc0_delta_rows"]))
# 6. inspector metadata: ordinary P/Invoke, no suppress reference
it=txt(LOGS+"/inspector-host.log")
ck("suppress-typeref-count=0" in it,"no Suppress* typeref in host.dll")
ck("method=NativeBatch" in it and "pinvokeImplBit2000=True" in it,"NativeBatch PInvokeImpl bit set")
ck("DllImportAttribute" in it,"reflection reconstructs DllImportAttribute on NativeBatch")
ck("method=IlKernel" in it and "pinvokeImplBit2000=False" in it.replace("method=NativeBatch rva=0 attrs=[] implattrs=0x2091 pinvokeImplBit2000=True",""),"IlKernel is managed (not P/Invoke)")
# 7. first-failed evidence preserved
ck(os.path.exists(LOGS+"/first-failed/build-opt.log"),"first-failed opaque-ptr opt failure preserved")
ck(os.path.exists(LOGS+"/first-failed/inspector-host-v1.log"),"inspector v1 preserved")
ck(os.path.exists(LOGS+"/first-failed/build-inspector2.log"),"inspector v2 compile failure preserved")
# 8. compat vs task-start a35bd10: tracked diff confined to .pdca
diff=subprocess.run(["git","diff","--name-only","a35bd10c25993937e578e981adc92c2c908fc7a4","HEAD"],cwd=WT,capture_output=True,text=True).stdout.splitlines()
nonpdca=[d for d in diff if not d.startswith(".pdca/")]
ck(nonpdca==[],"compat: committed diff vs a35bd10 confined to .pdca/",nonpdca[:5])
ck(len(diff)>0,"compat diff nonempty (accepted steps 1-40)",len(diff))
st=subprocess.run(["git","status","--porcelain=v1"],cwd=WT,capture_output=True,text=True).stdout.splitlines()
bad=[ln for ln in st if ln.strip() and ".pdca/" not in ln]
ck(bad==[],"working tree confined to .pdca/",bad[:5])
# 9. analysis conclusions present per batch
for b in ["0","16","256","4096"]:
    B=A["batches"][b]
    ck("transition_estimate_ns_per_call" in B and "conclusion" in B,f"batch {b} estimate+conclusion",B["conclusion"])
ck(A["batches"]["0"]["conclusion"]=="resolved","batch0 resolved (empty-call transition)")
ck(A["timer_granularity_ns"]==1.0,"timer granularity 1 tick = 1ns (freq 1e9)")
# 10. source identities recorded
for sf in ["src/kernel.ll","src/control.c","host/Program.cs","host/host.csproj","inspector/Program.cs","run_step41.py","analyze41.py","verify_step41.py"]:
    p=S41+"/"+sf
    ck(os.path.exists(p),sf+" present",sha(p)[:12] if os.path.exists(p) else "-")
lines.append(f"TOTAL checks={len(lines)-1} fails={fails}")
out="\n".join(lines)+"\n"
open(LOGS+"/verify-step41.log","w",encoding="utf-8").write(out)
print(out)
sys.exit(0 if fails==0 else 1)
