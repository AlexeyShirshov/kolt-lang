#!/usr/bin/env python3
p="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step36/collect_compat36.py"
t=open(p,encoding="utf-8").read()
t=t.replace("Step 35 compatibility collector", "Step 36 compatibility collector")
t=t.replace("/rv1/step35", "/rv1/step36")
t=t.replace("compat-step35.log", "compat-step36.log")
t=t.replace("task-start-compat-step35.log", "task-start-compat-step36.log")
t=t.replace("# compat step35 vs HEAD", "# compat step36 vs HEAD")
t=t.replace("# task-start compat step35", "# task-start compat step36")
t=t.replace("only status/step35 evidence", "only status/step36 evidence")
assert "step35" not in t.lower().replace("step36",""), [ln for ln in t.splitlines() if "step35" in ln.lower()]
open(p,"w",encoding="utf-8").write(t)
print("adapted collect_compat36.py step35->step36")
