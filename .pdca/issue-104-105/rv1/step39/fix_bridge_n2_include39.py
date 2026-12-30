#!/usr/bin/env python3
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/bridge/bridge.c"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="df83873cc959b43568b98b1a5d46dbf641cdb33dac2a0e87be2d164755db1ab6", pre
t=open(P,encoding="utf-8").read()
assert t.count("#include <string.h>\n")==1
t=t.replace("#include <string.h>\n","#include <string.h>\n#include <stdint.h>\n",1)
open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"fix_bridge_n2_include39 OK post_sha={sha(P)}")
