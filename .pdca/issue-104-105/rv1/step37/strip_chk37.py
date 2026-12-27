#!/usr/bin/env python3
P="/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step37/close_act_status37.py"
lines=open(P,encoding="utf-8").read().splitlines(keepends=True)
assert lines[36].startswith('chk="шаг 37'), lines[36][:80]
assert lines[37].startswith("assert t.count(chk)"), lines[37][:80]
assert lines[38].startswith("t=t.replace(chk,"), lines[38][:80]
del lines[36:39]
open(P,"w",encoding="utf-8").write("".join(lines))
print("stripped chk block from close_act_status37.py")
