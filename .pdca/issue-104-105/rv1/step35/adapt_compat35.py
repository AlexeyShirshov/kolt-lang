import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step35/collect_compat35.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
assert sha(P)=="b57ce03175ff3cbaa9fbdfdc6887cd282174014c82703510221c023c9cfb7973", sha(P)
t=open(P,encoding="utf-8").read()
t=t.replace("Step 34 compatibility collector","Step 35 compatibility collector")
t=t.replace("/rv1/step34","/rv1/step35")
t=t.replace("compat-step34.log","compat-step35.log")
t=t.replace("task-start-compat-step34.log","task-start-compat-step35.log")
t=t.replace("# compat step34 vs HEAD","# compat step35 vs HEAD")
t=t.replace("only status/step34 evidence","only status/step35 evidence")
t=t.replace("# task-start compat step34","# task-start compat step35")
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"adapted compat sha256={sha(P)}")
