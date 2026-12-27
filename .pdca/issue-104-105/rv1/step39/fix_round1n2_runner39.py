#!/usr/bin/env python3
import hashlib, os, shutil
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
STEP=WT+"/.pdca/issue-104-105/rv1/step39"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
# preserve first n2 runner attempt (expectation defects only)
dst=STEP+"/logs/first-failed-round1-n2"; os.makedirs(dst,exist_ok=True)
for fn in ("round1-n2-summary.log","run-stale-query-seed7.log"):
    shutil.copyfile(f"{STEP}/logs/round1-n2/{fn}", f"{dst}/{fn}")
P=STEP+"/run_round1_probe39_n2.py"
t=open(P,encoding="utf-8").read()
def rep(old,new):
    global t
    assert t.count(old)==1,(t.count(old),old[:160]); t=t.replace(old,new,1)
rep("""    if fld(before,"samePointerAsSaved") not in ("True","False"): problems.append("samePointer missing")
    if fld(before,"savedToken")!=fld(before,"curToken"): problems.append("saved/cur token handle differ (natural reuse not observed)")""",
"""    if fld(before,"samePointerAsSaved")!="False": problems.append("saved/cur handles unexpectedly equal (generation-aware handles must differ)")
    try:
        _sv=int(fld(before,"savedToken"),16); _cv=int(fld(before,"curToken"),16)
        if (_sv & 7) != (_cv & 7) or (_sv >> 3) != 1 or (_cv >> 3) != 9: problems.append("saved/cur handles not same-slot generations 1/9")
    except Exception:
        problems.append("handle parse failed")""")
rep('    exp_result="50" if seed==7 else "1035"',
    '    exp_result="50" if seed==7 else "1043"')
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_round1n2_runner39 OK post_sha={sha(P)} preserved=logs/first-failed-round1-n2/")
