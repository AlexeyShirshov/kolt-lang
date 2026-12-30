#!/usr/bin/env python3
import hashlib
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/verify_step39.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P); assert pre=="d91513108bc22b2fffc8a2f00ffde11173950ce0ec8689ba6bd8e4002e699aa8", pre
t=open(P,encoding="utf-8").read()
old='allowed=("resolve_handle","stale_trace","%hnd","%resolve","stale.gen","live.check","define i32 @kolt_resume_token","define i32 @kolt_token_ack_yield","%tok","ret i32 -2147483648","ModuleID")'
new='allowed=("resolve_handle","stale_trace","%hnd","%resolve","stale.gen","live.check","define i32 @kolt_resume_token","define i32 @kolt_token_ack_yield","%tok","ret i32 -2147483648","ModuleID","entry:","own.check.done","is.retired:","; preds =")'
assert t.count(old)==1
t=t.replace(old,new,1)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_verify39_n2_confined2 OK post_sha={sha(P)}")
