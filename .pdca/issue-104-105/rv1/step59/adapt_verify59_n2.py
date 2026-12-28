#!/usr/bin/env python3
"""Verifier n=2 adaptation for corrective fix 1: host statics for the
deferred release and a per-seed runtime check that the rooted handle is
released exactly once strictly after both attempt boundaries
(trampoline return + teardown wait/join) and before destroys."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step59/verify_step59.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="32509a72684e20b54ffc0fcdd7eaf7c01ff1dc8177b78b60e546d79af02ab8b9", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    assert t.count(old)==cnt, (t.count(old), old[:200])
    t=t.replace(old,new,cnt)
# static checks before late-teardown host anchor
static = '''_i_relcb59 = host.find("private static int OnReleaseCallback")
_i_reg59 = host.find("private static int OnRegisterContinuationCallback", _i_relcb59)
_relseg59 = host[_i_relcb59:_i_reg59] if 0 <= _i_relcb59 < _i_reg59 else ""
check("host-gcoverlap-deferred-release-callback",
      '"gc-own-resume"' in _relseg59 and "TASK_RELEASE_CALLBACK_DEFERRED" in _relseg59
      and "_gcOverlapHandleDeferred = true;" in _relseg59
      and 0 < _relseg59.find("TASK_RELEASE_CALLBACK_DEFERRED") < _relseg59.find("int ret = ReleaseHandle(id);"))
_i_join59 = host.find("HOST_OWN_TEARDOWN_JOINED")
_i_hrel59 = host.find("HOST_GCOVERLAP_HANDLE_RELEASE", _i_join59)
check("host-gcoverlap-handle-release-after-join",
      0 < _i_join59 < _i_hrel59
      and "ReleaseHandle(handle)" in host[_i_join59:_i_hrel59 + 200],
      f"indices joined/handle_release={_i_join59}/{_i_hrel59}")
'''
anchor = '_i_td = host.find("HOST_LATE_TEARDOWN_BEGIN")'
rep(anchor, static + anchor)
# runtime check before single-resume check in 4g section
rep('''          f"gen2 before/after/delta={gb2}/{ga2}/{gd2}")
    check(f"{name}-single-resume-same-frame",''',
'''          f"gen2 before/after/delta={gb2}/{ga2}/{gd2}")
    def _wline2(tag, _out=out):
        return next((ln for ln in _out.splitlines() if ln.startswith(tag)), "")
    deferred = _wline2("TASK_RELEASE_CALLBACK_DEFERRED")
    hrel = _wline2("HOST_GCOVERLAP_HANDLE_RELEASE")
    check(f"{name}-handle-released-after-both-attempts",
          out.count("TASK_RELEASE_CALLBACK_DEFERRED") == 1 and out.count("TASK_RELEASE_CALLBACK ") == 0
          and out.count("HOST_GCOVERLAP_HANDLE_RELEASE") == 1
          and fld(deferred, "handle") == "1" and fld(deferred, "ret") == "1" and fld(deferred, "deferred") == "True"
          and fld(deferred, "bridge_release_callbacks") == "1" and fld(deferred, "liveRoots") == "1"
          and fld(deferred, "releaseCount") == "0"
          and fld(hrel, "handle") == "1" and fld(hrel, "taskId") == fld(ob, "taskObjectId") and fld(hrel, "token") == tok
          and fld(hrel, "first") == "1" and fld(hrel, "deferredCallbackSeen") == "1"
          and fld(hrel, "joined") == "True" and fld(hrel, "closeRet") == "2" and fld(hrel, "ownershipState") == "3"
          and fld(hrel, "continuationEnter") == "1" and fld(hrel, "continuationAfter") == "1"
          and fld(hrel, "liveRoots") == "0" and fld(hrel, "releaseCount") == "1"
          and fld(rl, "releaseCount") == "1"
          and 0 <= out.find("TASK_RELEASE_CALLBACK_DEFERRED") < out.find("OWNERSHIP_RESUME_RELEASED")
          < out.find("CLR_CONTINUATION_AFTER_TRAMPOLINE") < out.find("OWNERSHIP_TEARDOWN_WAIT_RETURNED")
          < out.find("HOST_OWN_TEARDOWN_JOINED") < out.find("HOST_GCOVERLAP_HANDLE_RELEASE")
          < out.find("HOST_DESTROY_CHILD "))
    check(f"{name}-single-resume-same-frame",''')
# extend 4g order list with deferred + handle-release markers
rep('''            "OWN_RESUME_INSIDE_RELEASED",
            "TASK_RESULT_EXTRACT ", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
            "HOST_OWN_TEARDOWN_JOINED", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",''',
'''            "OWN_RESUME_INSIDE_RELEASED",
            "TASK_RESULT_EXTRACT ", "TASK_RELEASE_CALLBACK_DEFERRED", "RESUME_TRACE stage=2", "RESUME_TRACE stage=3",
            "OWNERSHIP_RESUME_RELEASED", "OWNERSHIP_TEARDOWN_WAIT_RETURNED",
            "HOST_OWN_TEARDOWN_JOINED", "HOST_GCOVERLAP_HANDLE_RELEASE", "HOST_RESUME_OBSERVED", "RESUME_TRACE stage=9", "HOST_TRAMPOLINE_REPROBE",''')
open(P,"w",encoding="utf-8").write(t)
print(f"adapted verifier n2 pre={pre} post={sha(P)} size={os.path.getsize(P)}")
