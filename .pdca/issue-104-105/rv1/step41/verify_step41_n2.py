#!/usr/bin/env python3
"""Step 41 corrective n=2 verifier: snapshots, untouched raw artifacts,
attribution/boundary/denominator wording, corrected summary, inspection log,
compat. Writes logs/verify-step41-n2.log; exit 0 iff all PASS.
Preserves original logs/verify-step41.log (46/46) unchanged."""
import hashlib, os, subprocess, sys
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
# snapshots
ck(sha(S41+"/n1-snapshots/manifest.log")=="795ee358ef4479bc877da68d9a3a9d56b0f44b4a6c81f4a7f2b5c6dadd925435","n1 manifest sha","795ee358…")
ck(sha(S41+"/n1-snapshots/status-n1-frozen.md")=="451ae165c828e2bb715cf6251184be0c53691adbffb6c4f99bf257f9b8f077a0","n1 status snapshot = attested pair")
man={}
for ln in txt(S41+"/n1-snapshots/manifest.log").splitlines():
    parts=ln.split("  ")
    if len(parts)==2:
        man[parts[1].split(" -> ")[0]]=parts[0]
bad=[]
for rel,h in man.items():
    if rel=="STATUS": continue
    p=S41+"/n1-snapshots/"+rel.replace("/","__")
    if not os.path.isfile(p) or sha(p)!=h: bad.append(rel)
ck(not bad,"all n1 snapshot files match manifest",bad[:4])
ck(sha(S41+"/check-report-step41-r1.md")=="ad78364af64f01e3996f4ed2ec1712bdd8fcb77d94960528729d1e595f5e935b","CHECK r1 pinned sha")
ck(sha(S41+"/step41-kernel-equivalence-allocation-observation.md")=="95e46b3fa1afb601b28eb1a9d44e2bab1c14339d72ef55e6901d9881a2618180","scout observation pinned sha")
# raw artifacts untouched (measured kernels/results/raw logs preserved)
pins={"src/kernel.ll":"a63359b83bfa52bedc51869414ba24058c376671a7d28f75503470b2c8cc9dda",
"src/control.c":"d67d2c6846bb9b1b97b2131d3e602f7c086622dc4ccc4188aee67de41bb8fb6b",
"host/Program.cs":"2fd46c13cc5267663465578ce36c1023476727b283b3a6ece09ad4121787517c",
"build/kernel.o":"fe02a819b9399fd50be497c885da5afaf7676bc45f5e46ce6dfc3a343533ca92",
"build/libsyncbase.so":"d649a1a2a0ea6e2f14cfc50a77d0631d2f2f676ad47a1ff3eecd0aa085e26e3d",
"logs/analysis41.json":"6a6378a202c9886a85988404f5c2e6f24606b6f5a335da91eedd246eaf23ad13",
"logs/host-timing-1.log":"5ebe1b1989f18627dcb276903e5f88582b10a5f32f55aec524b83ea8dff14cdb",
"logs/control-timing-1.log":"379049c08983742e6c5729799e48461578d696a5dc8d80e8eb71253f3368d8fd",
"logs/control-timing-2.log":"10e8c5313600d7c422f70e3a2ebf2792e6147e32ba19fdf72d36140d5e49d27a",
"logs/verify-step41.log":"313b630018a67f6ec648cc65dc9cb317e3c84743f8773bb07912532d0908de8c"}
for rel,h in pins.items():
    ck(sha(S41+"/"+rel)==h,f"untouched {rel}")
ck(sha(WT+"/.pdca/issue-104-105/rv1/plan-step41-boundary.md")=="1f61e7f76d09b7a6b24a220d59a62dd2bafd36a9e303f8c757053c3d6e551fc3","PLAN sha unchanged")
ck("TOTAL checks=46 fails=0" in txt(LOGS+"/verify-step41.log"),"original verifier 46/46 preserved (TOTAL checks=46 fails=0)")
# attribution wording (BASE-2 fix)
obs=txt(S41+"/observation-step41.md")
ck("не является изолированной стоимостью CLR-перехода" in obs,"attribution: not isolated CLR transition cost")
ck("обвязку P/Invoke" in obs and "не разделены" in obs,"attribution: plumbing+caller loops inseparable stated")
ck("разность медиан ordinary P/Invoke пути (7.413 нс/вызов) и native-only контроля (1.470 нс/вызов)" in obs,"attribution: batch0 = median difference stated with numbers")
ck(obs.count("INCONCLUSIVE")>=2,"batches 16/256/4096 remain INCONCLUSIVE",obs.count("INCONCLUSIVE"))
# allocation boundary exact statement
ck("Runtime-счётчика native-аллокаций и полного наблюдения native-пути в сохранённых свидетельствах нет" in obs,"allocation boundary: no runtime native counter stated")
ck("только цикл вызовов `batch` между двумя `clock_gettime`" in obs,"allocation boundary: native interval = batch call loop only")
ck("managed-счётчик native-аллокации не видит" in obs,"allocation boundary: managed counter limitation stated")
# denominators
ck("200000/50000/8000/300" in obs and "количества повторов (repetitions)" in obs,"denominators clarified in observation")
ck("ошибкой маркировки сводки (не расчёта" in obs,"denominator labelling error acknowledged (not calculation)")
cs=txt(LOGS+"/analysis41-corrected-summary.log")
ck("calls_per_repeat=200000" in cs and "calls_per_repeat=50000" in cs and "calls_per_repeat=8000" in cs and "calls_per_repeat=300" in cs,"corrected summary calls_per_repeat values")
ck("repetitions il=31 pinvoke=31 nativeonly=62 (2x31)" in cs,"corrected summary repetition counts 31/31/62")
ck("NOT isolated CLR transition cost" in cs,"corrected summary attribution note")
# inspection log (saved artifacts only)
ins=txt(LOGS+"/inspection-n2.log")
ck("EMPTY (no undefined symbols)" in ins,"inspection: kernel.o no undefined symbols")
ck("ir_call_grep_exit=1" in ins,"inspection: no call instructions in IR")
ck("T batch" in ins,"inspection: batch exported in libsyncbase.so")
for rel in ["src/kernel.ll","build/kernel.o","logs/analysis41.json"]:
    ck(f"{sha(S41+'/'+rel)}  {rel}" in ins,f"inspection hash recomputed {rel}")
# do-report corrective section
dr=txt(S41+"/do-report-step41.md")
ck("Corrective n=2" in dr and "step41-baseline-overhead-attribution" in dr,"do-report corrective section present")
# compat
diff=subprocess.run(["git","diff","--name-only","a35bd10c25993937e578e981adc92c2c908fc7a4","HEAD"],cwd=WT,capture_output=True,text=True).stdout.splitlines()
nonpdca=[d for d in diff if not d.startswith(".pdca/")]
ck(nonpdca==[],"compat: committed diff vs a35bd10 confined to .pdca/",nonpdca[:5])
st=subprocess.run(["git","status","--porcelain=v1"],cwd=WT,capture_output=True,text=True).stdout.splitlines()
bad2=[ln for ln in st if ln.strip() and ".pdca/" not in ln]
ck(bad2==[],"working tree confined to .pdca/",bad2[:5])
lines.append(f"TOTAL checks={len(lines)} fails={fails}")
out="\n".join(lines)+"\n"
open(LOGS+"/verify-step41-n2.log","w",encoding="utf-8").write(out)
print(out)
sys.exit(0 if fails==0 else 1)
