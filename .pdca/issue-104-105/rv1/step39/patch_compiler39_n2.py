#!/usr/bin/env python3
"""Step 39 corrective n=2 compiler patch (recorded).
Generated @kolt_resume_token and @kolt_token_ack_yield now take the
host-presented generation-aware handle (still i8* carrier):
their first action resolves it through
kolt_clr_token_resolve_handle; a null result (stale generation,
retired token, unknown handle) traces stage 13 via
kolt_clr_token_stale_trace and returns INT_MIN before any
ownership/frame/token access. On a live generation match the
resolved struct pointer feeds the unchanged claim protocol.
All other generated code (ramp, claim point, resume segments,
coroutine shapes) is unchanged."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step39/compiler/kolt_repeat_native.py"
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
pre=sha(P)
assert pre=="7212801888aeded13c917347ef67ed6465800fbbde65ff7b78b9d039db626c1d", pre
t=open(P,encoding="utf-8").read()
def rep(old,new,cnt=1):
    global t
    n=t.count(old); assert n==cnt,(n,old[:200]); t=t.replace(old,new,cnt)

rep("""Scope of the synchronization claim: the controlled orderings exercised""",
"""Step 39 corrective (n=2): the exported completion/ack entries take
the host-presented generation-aware opaque handle (still carried
as i8*). Their first action resolves it through the bridge
(kolt_clr_token_resolve_handle): only a live record whose
generation equals the presented generation yields the struct
pointer; any mismatch (former token after natural pool-slot
reuse, retired token, unknown handle) traces stage 13 and
returns INT_MIN before ownership, token-field or frame access.
The internal claim protocol, ramp and resume segments are
unchanged and operate on the resolved struct pointer.

Scope of the synchronization claim: the controlled orderings exercised""")

rep("""        lines.append("declare i32 @kolt_clr_token_ownership_release_resume(i8*)")""",
"""        lines.append("declare i32 @kolt_clr_token_ownership_release_resume(i8*)")
        lines.append("declare i8* @kolt_clr_token_resolve_handle(i8*)")
        lines.append("declare void @kolt_clr_token_stale_trace(i8*)")""")

rep("""        lines.append("define i32 @kolt_resume_token(i8* %tok) {")
        lines.append("entry:")
        lines.append("  %own = call i32 @kolt_clr_token_ownership_try_resume(i8* %tok)")""",
"""        lines.append("define i32 @kolt_resume_token(i8* %hnd) {")
        lines.append("entry:")
        lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")
        lines.append("  %resolve.bad = icmp eq i8* %tok, null")
        lines.append("  br i1 %resolve.bad, label %stale.gen, label %live.check")
        lines.append("stale.gen:")
        lines.append("  call void @kolt_clr_token_stale_trace(i8* %hnd)")
        lines.append("  ret i32 -2147483648")
        lines.append("live.check:")
        lines.append("  %own = call i32 @kolt_clr_token_ownership_try_resume(i8* %tok)")""")

rep("""        lines.append("define i32 @kolt_token_ack_yield(i8* %tok) {")
        lines.append("entry:")
        lines.append("  %retired = call i1 @kolt_clr_token_is_retired(i8* %tok)")""",
"""        lines.append("define i32 @kolt_token_ack_yield(i8* %hnd) {")
        lines.append("entry:")
        lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")
        lines.append("  %resolve.bad = icmp eq i8* %tok, null")
        lines.append("  br i1 %resolve.bad, label %stale.gen, label %live.check")
        lines.append("stale.gen:")
        lines.append("  call void @kolt_clr_token_stale_trace(i8* %hnd)")
        lines.append("  ret i32 -2147483648")
        lines.append("live.check:")
        lines.append("  %retired = call i1 @kolt_clr_token_is_retired(i8* %tok)")""")

open(P,"w",encoding="utf-8",newline="\n").write(t)
print(f"patch_compiler39_n2 OK pre_sha={pre} post_sha={sha(P)} size={os.path.getsize(P)}")
