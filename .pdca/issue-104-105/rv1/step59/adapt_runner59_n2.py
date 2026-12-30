#!/usr/bin/env python3
"""Runner n=2 adaptation for corrective fix 1: gc-own-resume loop now
also requires the deferred release callback (root live), zero immediate
release callbacks, and the single actual handle release strictly after
teardown join and before destroys; summary note updated."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/run_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="5138a6aaac462d564e62f408e720a93a6e21a2223ddf2045bd6ad772caed5fa9", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
rep('''        overlap_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_COLLECT_RETURNED")), "")''',
'''        overlap_ret = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_COLLECT_RETURNED")), "")
        deferred_ret = next((ln for ln in out.splitlines() if ln.startswith("TASK_RELEASE_CALLBACK_DEFERRED")), "")
        handle_rel = next((ln for ln in out.splitlines() if ln.startswith("HOST_GCOVERLAP_HANDLE_RELEASE")), "")''')
rep('''                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("HOST_GC_BEGIN") != 0 \\''',
'''                or out.count("HOST_GC_COLLECT_RETURNED") != 0 or out.count("HOST_GC_BEGIN") != 0 \\
                or out.count("TASK_RELEASE_CALLBACK_DEFERRED") != 1 or out.count("TASK_RELEASE_CALLBACK ") != 0 \\
                or out.count("HOST_GCOVERLAP_HANDLE_RELEASE") != 1 \\
                or "deferred=true" not in deferred_ret or "liveRoots=1" not in deferred_ret \\
                or "releaseCount=0" not in deferred_ret or "bridge_release_callbacks=1" not in deferred_ret \\
                or "first=1" not in handle_rel or "deferredCallbackSeen=1" not in handle_rel \\
                or "joined=True" not in handle_rel or "continuationAfter=1" not in handle_rel \\
                or "liveRoots=0" not in handle_rel or "releaseCount=1" not in handle_rel \\
                or "releaseCount=1" not in rl \\''')
rep('''                        < out.find("HOST_GCOVERLAP_CONFIRMED") < out.find("OWN_RESUME_INSIDE_RELEASED") \\
                        < out.find("TASK_RESULT_EXTRACT ")):''',
'''                        < out.find("HOST_GCOVERLAP_CONFIRMED") < out.find("OWN_RESUME_INSIDE_RELEASED") \\
                        < out.find("TASK_RESULT_EXTRACT ") \\
                        and out.find("TASK_RELEASE_CALLBACK_DEFERRED") < out.find("OWNERSHIP_RESUME_RELEASED") \\
                        < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED") < out.find("HOST_OWN_TEARDOWN_JOINED") \\
                        < out.find("HOST_GCOVERLAP_HANDLE_RELEASE") < out.find("HOST_DESTROY_CHILD ")):''')
rep("generated HELD->DONE release < teardown joined deferred < generic exactly-once cleanup",
    "generated HELD->DONE release (its release callback DEFERRED via TASK_RELEASE_CALLBACK_DEFERRED with liveRoots=1/releaseCount=0, corrective fix 1) < teardown joined deferred < HOST_GCOVERLAP_HANDLE_RELEASE (single actual rooted-handle release only after trampoline return and teardown join) < generic exactly-once frame/token cleanup")
# loop extra text: mention deferred release
rep("generated release HELD->DONE wakes teardown, teardown joins deferred before loop-owner cleanup destroys/releases exactly once; checked independently by own_predicate59.py receipts)\")",
    "generated release HELD->DONE wakes teardown, teardown joins deferred, and only then loop-owner A performs the single deferred rooted-handle release (TASK_RELEASE_CALLBACK_DEFERRED during the resume segment kept the root live; HOST_GCOVERLAP_HANDLE_RELEASE after join) before destroying/releasing frame/token exactly once; checked independently by own_predicate59.py receipts)\")")
open(P,"w",encoding="utf-8").write(t)
print(f"adapted runner n2 pre={pre} post={sha(P)} size={os.path.getsize(P)}")
