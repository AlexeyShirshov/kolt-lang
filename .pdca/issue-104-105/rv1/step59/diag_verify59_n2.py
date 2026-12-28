#!/usr/bin/env python3
import importlib.util, re
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
spec=importlib.util.spec_from_file_location("v", WT+"/.pdca/issue-104-105/rv1/step59/verify_step59.py")
# do not exec (it runs checks); replicate log_parts/fld only
text=open(WT+"/.pdca/issue-104-105/rv1/step59/logs/run-gc-own-resume-seed7.log",encoding="utf-8",errors="replace").read()
m=re.search(r"--- stdout ---\n(.*?)(?:--- stderr ---|\Z)", text, re.S)
out=m.group(1)
def fld(line,key):
    mm=re.search(rf"\b{re.escape(key)}=([^\s]+)", line or "")
    return mm.group(1) if mm else None
def line_of(tag):
    return next((ln for ln in out.splitlines() if ln.startswith(tag)), "")
ob=line_of("HOST_OWN_BEGIN"); tok=fld(line_of("CONTINUATION_REGISTERED"),"token")
deferred=line_of("TASK_RELEASE_CALLBACK_DEFERRED"); hrel=line_of("HOST_GCOVERLAP_HANDLE_RELEASE")
rl=next(ln for ln in out.splitlines() if ln.startswith("RESULT="))
checks={
 "count_deferred": out.count("TASK_RELEASE_CALLBACK_DEFERRED")==1,
 "count_immediate0": out.count("TASK_RELEASE_CALLBACK ")==0,
 "count_hrel": out.count("HOST_GCOVERLAP_HANDLE_RELEASE")==1,
 "def_handle": fld(deferred,"handle")=="1",
 "def_ret": fld(deferred,"ret")=="1",
 "def_deferred_true": fld(deferred,"deferred")=="True",
 "def_callbacks": fld(deferred,"bridge_release_callbacks")=="1",
 "def_liveRoots": fld(deferred,"liveRoots")=="1",
 "def_releaseCount": fld(deferred,"releaseCount")=="0",
 "hrel_handle": fld(hrel,"handle")=="1",
 "hrel_taskId": fld(hrel,"taskId")==fld(ob,"taskObjectId"),
 "hrel_token": fld(hrel,"token")==tok,
 "hrel_first": fld(hrel,"first")=="1",
 "hrel_seen": fld(hrel,"deferredCallbackSeen")=="1",
 "hrel_joined": fld(hrel,"joined")=="True",
 "hrel_closeRet": fld(hrel,"closeRet")=="2",
 "hrel_state": fld(hrel,"ownershipState")=="3",
 "hrel_enter": fld(hrel,"continuationEnter")=="1",
 "hrel_after": fld(hrel,"continuationAfter")=="1",
 "hrel_liveRoots": fld(hrel,"liveRoots")=="0",
 "hrel_releaseCount": fld(hrel,"releaseCount")=="1",
 "rl_releaseCount": fld(rl,"releaseCount")=="1",
}
for k,v in checks.items():
    print(k,v)
marks=["TASK_RELEASE_CALLBACK_DEFERRED","OWNERSHIP_RESUME_RELEASED","CLR_CONTINUATION_AFTER_TRAMPOLINE","OWNERSHIP_TEARDOWN_WAIT_RETURNED","HOST_OWN_TEARDOWN_JOINED","HOST_GCOVERLAP_HANDLE_RELEASE","HOST_DESTROY_CHILD "]
idx=[out.find(x) for x in marks]
print("indices", list(zip(marks,idx)), "sorted", idx==sorted(idx) and all(i>=0 for i in idx))
print("deferred_line:", deferred)
print("hrel_line:", hrel)
print("ob taskObjectId:", fld(ob,"taskObjectId"), "tok:", tok)
