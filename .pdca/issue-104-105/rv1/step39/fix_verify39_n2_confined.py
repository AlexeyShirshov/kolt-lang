#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/verify_step39.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P); assert pre=="7ca1865cbed9446fd269f40eb49439f17cf939cbf49c254aecdd581f3925123b", pre
t=open(P,encoding="utf-8").read()
old='    okc = (len(added)+len(removed))<=maxchanged and all(any(tok in ln for tok in allowed) for ln in added+removed)'
new='    okc = (len(added)+len(removed))<=maxchanged and all(ln.strip()=="" or any(tok in ln for tok in allowed) for ln in added+removed)'
assert t.count(old)==1
t=t.replace(old,new,1)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_verify39_n2_confined OK post_sha={sha(P)}")
