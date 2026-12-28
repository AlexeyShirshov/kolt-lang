#!/usr/bin/env python3
"""Predicate n=2 adaptation for corrective fix 1 (defect
105-GC-OVERLAP-3/root-release-before-both-attempts-end): gc-own-resume
acceptance now additionally requires the generated release callback to
be DEFERRED (root still live) and the single actual rooted-handle
release (HOST_GCOVERLAP_HANDLE_RELEASE) strictly after the trampoline
return/wait-return/join boundary and before frame destroys."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/own_predicate59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="bac6e307df3939565b937ba695f060e24fcbbdd07d8365b8a2eecd0c8a69ea17", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# insert deferred/handle checks before the causal-order comment in evaluate_gc_overlap
anchor = """    # Causal order: GC strictly inside the overlap, distinguishing GC"""
block = """    deferred = exactly("TASK_RELEASE_CALLBACK_DEFERRED", 1)
    if fld(deferred, "handle") != "1" or fld(deferred, "ret") != "1" or fld(deferred, "deferred") != "True" \\
            or fld(deferred, "bridge_release_callbacks") != "1" or fld(deferred, "liveRoots") != "1" \\
            or fld(deferred, "releaseCount") != "0":
        reasons.append("TASK_RELEASE_CALLBACK_DEFERRED does not prove the generated release request was recorded while the rooted handle stayed live (liveRoots=1 releaseCount=0)")
    if count("TASK_RELEASE_CALLBACK ") != 0:
        reasons.append("immediate TASK_RELEASE_CALLBACK present in gc-own trace (rooted handle freed before both attempts ended — the n=1 defect)")
    hrel = exactly("HOST_GCOVERLAP_HANDLE_RELEASE", 1)
    if fld(hrel, "handle") != "1" or fld(hrel, "taskId") != task_obj_id or fld(hrel, "token") != tok \\
            or fld(hrel, "first") != "1" or fld(hrel, "deferredCallbackSeen") != "1" \\
            or fld(hrel, "joined") != "True" or fld(hrel, "closeRet") != "2" \\
            or fld(hrel, "ownershipState") != "3" \\
            or fld(hrel, "continuationEnter") != "1" or fld(hrel, "continuationAfter") != "1" \\
            or fld(hrel, "liveRoots") != "0" or fld(hrel, "releaseCount") != "1":
        reasons.append("HOST_GCOVERLAP_HANDLE_RELEASE does not prove the single actual rooted-handle release after trampoline return (continuationAfter=1) and teardown join, bound to the same handle/task/token")
    if fld(rl, "releaseCount") != "1":
        reasons.append("RESULT releaseCount != 1 (rooted handle not released exactly once)")
"""
rep(anchor, block + anchor)
# extend order list
rep('''             "HOST_GCOVERLAP_CONFIRMED", "OWN_RESUME_INSIDE_RELEASED",
             "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=3",
             "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
             "HOST_OWN_TEARDOWN_JOINED", "HOST_DESTROY_CHILD "]''',
'''             "HOST_GCOVERLAP_CONFIRMED", "OWN_RESUME_INSIDE_RELEASED",
             "TASK_RESULT_EXTRACT ", "TASK_RELEASE_CALLBACK_DEFERRED", "RESUME_TRACE stage=3",
             "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
             "HOST_OWN_TEARDOWN_JOINED", "HOST_GCOVERLAP_HANDLE_RELEASE", "HOST_DESTROY_CHILD "]''')
rep('''    if not (idx(out, "HOST_GCOVERLAP_COLLECT_RETURNED") < idx(out, "OWN_RESUME_INSIDE_RELEASED")
            < idx(out, "TASK_RESULT_EXTRACT ")):''',
'''    if not (idx(out, "TASK_RELEASE_CALLBACK_DEFERRED") < idx(out, "OWNERSHIP_RESUME_RELEASED")
            < idx(out, "OWNERSHIP_TEARDOWN_WAIT_RETURNED") < idx(out, "HOST_OWN_TEARDOWN_JOINED")
            < idx(out, "HOST_GCOVERLAP_HANDLE_RELEASE") < idx(out, "HOST_DESTROY_CHILD ")):
        reasons.append("deferred-release order violated (actual handle release must follow both attempt boundaries: trampoline return and teardown wait/join, and precede frame destroys)")
    if not (idx(out, "HOST_GCOVERLAP_COLLECT_RETURNED") < idx(out, "OWN_RESUME_INSIDE_RELEASED")
            < idx(out, "TASK_RESULT_EXTRACT ")):''')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted predicate n2 pre={pre} post={sha(P)} size={os.path.getsize(P)}")
