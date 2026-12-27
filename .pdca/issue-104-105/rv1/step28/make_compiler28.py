#!/usr/bin/env python3
"""Build step28 compiler from the step27 copy: splice in coro emission.

Reads compiler/kolt_pending_native.py (byte copy of step27 compiler),
replaces emit_ir with pending-await coroutine emission, adds
validate_coro_shapes, updates the docstring paragraph and main().
The resulting compiler file is standalone."""
import hashlib, os
WT="/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P=WT+"/.pdca/issue-104-105/rv1/step28/compiler/kolt_pending_native.py"
src=open(P,encoding="utf-8").read()

old_doc = """Capability is NOT an execution claim. This subset lowers an await to a
completed-only fast path in ordinary (non-coroutine) IR: call the bridge
is_completed query; if the task is not completed, call
@kolt_clr_pending_unsupported and trap (pending lowering is unsupported
here -- no continuation registration, no suspension/resume, no blocking
wait, no polling). If completed, extract the result through the bridge,
release the rooted handle (its last use), and continue on the ordinary
path. No llvm.coro intrinsics are emitted anywhere."""
new_doc = """Pending-await lowering (the Step 28 change): a direct-await function
is emitted as a real LLVM coroutine ramp (llvm.coro.id/alloc/begin/save/
suspend/done/resume/destroy, coroutine.presplit, lowered by the pinned
LLVM 14 legacy coroutine passes in the runner). The initial segment
calls the bridge read_async, then the is_completed query. Completed:
extract + release + continue in the initial segment (the Step 27 fast
path, no registration). Pending: call the bridge
kolt_clr_task_register_continuation(handle, token) to register the CLR
Task continuation on the opaque operation token, then coro.suspend and
return the frame handle -- the coroutine genuinely yields; no blocking
wait and no polling anywhere. Values live across the suspend point
(seed parameter and task handle) are spilled into the coroutine frame
by the lowering. The exported @kolt_resume_token trampoline (plain C
ABI) claims the token exactly once (resume-count field), coro.resume's
the child frame, then coro.resume's the waiting propagated parent when
present, and returns the token result. A propagated (non-direct)
suspension-capable function is supported only in the documented
whole-return tail-call shape: its ramp starts the direct-await child
with the same token, suspends itself if the child is not done, and on
resume republishes the token result and marks the token done before
its final suspend. Token layout (compiler-internal native ABI, 64
bytes, zeroed by the bridge token_create): +0 child frame handle,
+8 parent frame handle, +16 i32 result, +20 i32 done, +24 i32
trampoline claim count, +28 i32 child-done-after-resume. The Kolt
subset here admits at most one await per function and a single
propagated tail-call parent (the host entry); other suspension shapes
are rejected exit 1. Early completion racing registration/suspension
is outside this step's checked scenario (the fixture gate holds
completion until after the yield is acknowledged)."""
assert old_doc in src
src = src.replace(old_doc, new_doc, 1)
src = src.replace("Isolated Step 27 prototype", "Isolated Step 28 prototype", 1)
src = src.replace("Successor of the accepted Step 25 (integer) and Step 26 (Task-obtain)\ncompilers, which are preserved unchanged; this is a separate file. It adds\nexactly one expressive step: awaiting an already-obtained Reader task in a\nnormal Int function, and calling such a function from a direct Kolt caller.",
"Successor of the accepted Step 25 (integer), Step 26 (Task-obtain) and\nStep 27 (completed fast-path) compilers, preserved unchanged; this is\na separate file. It adds exactly one expressive step: a genuinely\npending await -- registration, suspension at a real coroutine suspend\npoint, and one direct resume through the exported native trampoline.", 1)

VALIDATE = r'''

def validate_coro_shapes(funcs, graph, report):
    propagated = []
    for name, _params, rtype, (stmts, returned) in funcs:
        awaits = [i for i, (_l, _t, e) in enumerate(stmts) if e[0] == "await"]
        if len(awaits) > 1:
            raise Reject(
                f"unsupported: more than one await in {name!r} is outside "
                f"the Step 28 subset (single pending await only)")
        if report[name]["directAwait"]:
            ai = awaits[0]
            exprs = []
            for i, (_l, ltype, e) in enumerate(stmts):
                if i != ai and ltype == "Int":
                    exprs.append(e)
            if rtype == "Int":
                exprs.append(returned)
            acc = set()
            for e in exprs:
                callees_of(e, acc)
            bad = sorted(c for c in acc if report.get(c, {}).get("canSuspend"))
            if bad:
                raise Reject(
                    f"unsupported: suspension-capable call(s) {bad} inside "
                    f"direct-await function {name!r} are outside the "
                    f"Step 28 subset (the await itself is the only "
                    f"suspend point in this function)")
        elif report[name]["canSuspend"]:
            propagated.append(name)
            if (stmts or not (isinstance(returned, tuple)
                               and returned[0] == "call")
                    or not report.get(returned[1], {}).get("directAwait")):
                raise Reject(
                    f"unsupported: propagated suspension in {name!r} is "
                    f"supported only as a whole-return tail call to a "
                    f"direct-await function with no other statements")
    if len(propagated) > 1:
        raise Reject(
            "unsupported: more than one propagated suspension-capable "
            "function is outside the Step 28 subset")
    for name in propagated:
        for other, callees in graph.items():
            if other != name and name in callees:
                raise Reject(
                    f"unsupported: propagated function {name!r} called by "
                    f"{other!r} is outside the subset (it is the host "
                    f"entry, not an internal callee)")
    return propagated

'''

EMIT = r'''def emit_ir(funcs, report, basename):
    lines = []
    lines.append("; ModuleID = 'kolt-step28.pendingawait'")
    lines.append(f"; generated by isolated kolt_pending_native.py "
                 f"from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b in funcs:
        rep = report[name]
        lines.append(
            f"; kolt.step28.capability {name}: "
            f"canSuspend={'true' if rep['canSuspend'] else 'false'} "
            f"directAwait={'true' if rep['directAwait'] else 'false'} "
            f"callees={','.join(rep['callees']) if rep['callees'] else '-'} "
            f"reason=\"{rep['reason']}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    any_reader = any(
        expr[0] == "call_reader"
        for _n, _p, _r, (stmts, _ret) in funcs
        for _l, _t, expr in stmts)
    any_await = any(rep["directAwait"] for rep in report.values())
    any_coro = any(rep["canSuspend"] for rep in report.values())
    table = {n: (p, r, b) for n, p, r, b in funcs}
    if any_coro:
        lines.append("declare token @llvm.coro.id(i32, i8* readnone, i8* nocapture readonly, i8*) #0")
        lines.append("declare i32 @llvm.coro.size.i32() #1")
        lines.append("declare i1 @llvm.coro.alloc(token) #2")
        lines.append("declare i8* @llvm.coro.begin(token, i8*)")
        lines.append("declare token @llvm.coro.save(i8*) #2")
        lines.append("declare i8 @llvm.coro.suspend(token, i1) #2")
        lines.append("declare i1 @llvm.coro.done(i8* nocapture readonly) #3")
        lines.append("declare void @llvm.coro.resume(i8*)")
        lines.append("declare void @llvm.coro.destroy(i8*)")
        lines.append("declare i8* @llvm.coro.free(token, i8*)")
        lines.append("declare i1 @llvm.coro.end(i8*, i1) #2")
        lines.append("")
        lines.append("declare i8* @malloc(i64)")
        lines.append("declare void @free(i8*)")
        lines.append("")
    if any_reader:
        lines.append("declare i64 @kolt_clr_reader_read_async()")
    if any_await:
        lines.append("declare i32 @kolt_clr_task_is_completed(i64)")
        lines.append("declare i32 @kolt_clr_task_result_i32(i64)")
        lines.append("declare i32 @kolt_clr_task_release(i64)")
        lines.append("declare i32 @kolt_clr_task_register_continuation(i64, i8*)")
        lines.append("declare i8* @kolt_clr_token_create()")
        lines.append("declare void @kolt_clr_resume_trace(i32, i8*)")
    if any_reader or any_await:
        lines.append("")

    if any_coro:
        lines.append("define i1 @kolt_coro_done(i8* %0) {")
        lines.append("entry:")
        lines.append("  %done = call i1 @llvm.coro.done(i8* %0)")
        lines.append("  ret i1 %done")
        lines.append("}")
        lines.append("")
        lines.append("define i32 @kolt_coro_is_done(i8* %0) {")
        lines.append("entry:")
        lines.append("  %done = call i1 @kolt_coro_done(i8* %0)")
        lines.append("  %ext = zext i1 %done to i32")
        lines.append("  ret i32 %ext")
        lines.append("}")
        lines.append("")
        lines.append("define void @kolt_coro_destroy(i8* %0) {")
        lines.append("entry:")
        lines.append("  call void @llvm.coro.destroy(i8* %0)")
        lines.append("  ret void")
        lines.append("}")
        lines.append("")
        lines.append("; exported C ABI trampoline: claimed exactly once via token+24;")
        lines.append("; resumes child frame (+0), then parent frame (+8) when present;")
        lines.append("; returns token result (+16). Trace stages via bridge:")
        lines.append("; 1=enter 2=after-child 3=exit 9=refused-already-claimed.")
        lines.append("define i32 @kolt_resume_token(i8* %tok) {")
        lines.append("entry:")
        lines.append("  call void @kolt_clr_resume_trace(i32 1, i8* %tok)")
        lines.append("  %rcp = getelementptr inbounds i8, i8* %tok, i64 24")
        lines.append("  %rcq = bitcast i8* %rcp to i32*")
        lines.append("  %rc = load i32, i32* %rcq, align 4")
        lines.append("  %claimed = icmp ne i32 %rc, 0")
        lines.append("  br i1 %claimed, label %refused, label %claim")
        lines.append("claim:")
        lines.append("  store i32 1, i32* %rcq, align 4")
        lines.append("  %chp = getelementptr inbounds i8, i8* %tok, i64 0")
        lines.append("  %chq = bitcast i8* %chp to i8**")
        lines.append("  %child = load i8*, i8** %chq, align 8")
        lines.append("  %cd0 = call i1 @llvm.coro.done(i8* %child)")
        lines.append("  br i1 %cd0, label %after.child, label %do.resume.child")
        lines.append("do.resume.child:")
        lines.append("  call void @llvm.coro.resume(i8* %child)")
        lines.append("  br label %after.child")
        lines.append("after.child:")
        lines.append("  %cd = call i1 @llvm.coro.done(i8* %child)")
        lines.append("  %cde = zext i1 %cd to i32")
        lines.append("  %cdp = getelementptr inbounds i8, i8* %tok, i64 28")
        lines.append("  %cdq = bitcast i8* %cdp to i32*")
        lines.append("  store i32 %cde, i32* %cdq, align 4")
        lines.append("  call void @kolt_clr_resume_trace(i32 2, i8* %tok)")
        lines.append("  %pap = getelementptr inbounds i8, i8* %tok, i64 8")
        lines.append("  %paq = bitcast i8* %pap to i8**")
        lines.append("  %parent = load i8*, i8** %paq, align 8")
        lines.append("  %hasp = icmp ne i8* %parent, null")
        lines.append("  br i1 %hasp, label %check.parent, label %finish")
        lines.append("check.parent:")
        lines.append("  %pd0 = call i1 @llvm.coro.done(i8* %parent)")
        lines.append("  br i1 %pd0, label %finish, label %do.resume.parent")
        lines.append("do.resume.parent:")
        lines.append("  call void @llvm.coro.resume(i8* %parent)")
        lines.append("  br label %finish")
        lines.append("refused:")
        lines.append("  call void @kolt_clr_resume_trace(i32 9, i8* %tok)")
        lines.append("  br label %finish")
        lines.append("finish:")
        lines.append("  call void @kolt_clr_resume_trace(i32 3, i8* %tok)")
        lines.append("  %resp = getelementptr inbounds i8, i8* %tok, i64 16")
        lines.append("  %resq = bitcast i8* %resp to i32*")
        lines.append("  %res = load i32, i32* %resq, align 4")
        lines.append("  ret i32 %res")
        lines.append("}")
        lines.append("")

    propagated = [n for n, _p, _r, _b in funcs
                  if report[n]["canSuspend"] and not report[n]["directAwait"]]
    internal_coro = set()
    for n in propagated:
        internal_coro.add(table[n][2][1][1])

    def coro_begin(counter, token_field):
        def fresh():
            counter[0] += 1
            return f"%v{counter[0]}"
        lines.append("entry:")
        lines.append("  %id = call token @llvm.coro.id(i32 0, i8* null, i8* null, i8* null)")
        lines.append("  %need.alloc = call i1 @llvm.coro.alloc(token %id)")
        lines.append("  br i1 %need.alloc, label %alloc, label %begin")
        lines.append("alloc:")
        lines.append("  %size = call i32 @llvm.coro.size.i32()")
        lines.append("  %size.ext = zext i32 %size to i64")
        lines.append("  %mem = call i8* @malloc(i64 %size.ext)")
        lines.append("  br label %begin")
        lines.append("begin:")
        lines.append("  %mem.phi = phi i8* [ null, %entry ], [ %mem, %alloc ]")
        lines.append("  %hdl = call i8* @llvm.coro.begin(token %id, i8* %mem.phi)")
        lines.append("  %save = call token @llvm.coro.save(i8* %hdl)")
        p = fresh(); q = fresh()
        lines.append(f"  {p} = getelementptr inbounds i8, i8* %tok, i64 {token_field}")
        lines.append(f"  {q} = bitcast i8* {p} to i8**")
        lines.append(f"  store i8* %hdl, i8** {q}, align 8")
        return fresh

    def coro_final():
        lines.append("final_suspend:")
        lines.append("  %sf = call i8 @llvm.coro.suspend(token none, i1 true)")
        lines.append("  switch i8 %sf, label %suspend.exit [")
        lines.append("    i8 0, label %final.trap")
        lines.append("    i8 1, label %cleanup")
        lines.append("  ]")
        lines.append("final.trap:")
        lines.append("  unreachable")
        lines.append("cleanup:")
        lines.append("  %mem.free = call i8* @llvm.coro.free(token %id, i8* %hdl)")
        lines.append("  %need.free = icmp ne i8* %mem.free, null")
        lines.append("  br i1 %need.free, label %dyn.free, label %suspend.exit")
        lines.append("dyn.free:")
        lines.append("  call void @free(i8* %mem.free)")
        lines.append("  br label %suspend.exit")
        lines.append("suspend.exit:")
        lines.append("  %end = call i1 @llvm.coro.end(i8* %hdl, i1 false)")
        lines.append("  ret i8* %hdl")
        lines.append("}")

    def token_store_i32(fresh, field, operand, transform=None):
        p = fresh(); q = fresh()
        lines.append(f"  {p} = getelementptr inbounds i8, i8* %tok, i64 {field}")
        lines.append(f"  {q} = bitcast i8* {p} to i32*")
        lines.append(f"  store i32 {operand}, i32* {q}, align 4")

    def token_load_i32(fresh, field):
        p = fresh(); q = fresh(); v = fresh()
        lines.append(f"  {p} = getelementptr inbounds i8, i8* %tok, i64 {field}")
        lines.append(f"  {q} = bitcast i8* {p} to i32*")
        lines.append(f"  {v} = load i32, i32* {q}, align 4")
        return v

    for name, params, rtype, (stmts, returned) in funcs:
        if rtype == "Int" and report[name]["directAwait"]:
            counter = [0]
            def fresh(counter=counter):
                counter[0] += 1
                return f"%v{counter[0]}"
            def gen(node, env, fresh=fresh):
                kind = node[0]
                if kind == "lit":
                    return str(node[1])
                if kind == "var":
                    return env[node[1]]
                if kind == "neg":
                    operand = gen(node[1], env, fresh)
                    dest = fresh()
                    lines.append(f"  {dest} = sub i32 0, {operand}")
                    return dest
                if kind == "bin":
                    _, op, lhs, rhs = node
                    left = gen(lhs, env, fresh)
                    right = gen(rhs, env, fresh)
                    dest = fresh()
                    mnemonic = {"+": "add", "-": "sub", "*": "mul"}[op]
                    lines.append(f"  {dest} = {mnemonic} i32 {left}, {right}")
                    return dest
                if kind == "call":
                    _, callee, args = node
                    operands = [gen(a, env, fresh) for a in args]
                    dest = fresh()
                    typed = ", ".join(f"i32 {op}" for op in operands)
                    lines.append(f"  {dest} = call i32 @{callee}({typed})")
                    return dest
                raise AssertionError(kind)
            def emit_stmt(stmt, env, fresh=fresh, gen=gen):
                lname, ltype, expr = stmt
                if ltype == "OpaqueTask":
                    dest = fresh()
                    lines.append(f"  {dest} = call i64 @kolt_clr_reader_read_async()")
                    env[lname] = dest
                else:
                    env[lname] = gen(expr, env, fresh)
            ai = next(i for i, s in enumerate(stmts) if s[2][0] == "await")
            task_local = stmts[ai][2][1]
            await_name = stmts[ai][0]
            sig = ", ".join([f"i32 %{p}" for p, _t in params] + ["i8* %tok"])
            lines.append(f"define i8* @{name}.coro({sig}) #4 {{")
            fresh = coro_begin(counter, 0)
            counter[0] = counter[0]
            def fresh2(counter=counter):
                counter[0] += 1
                return f"%v{counter[0]}"
            env = {p: f"%{p}" for p, _t in params}
            for stmt in stmts[:ai]:
                emit_stmt(stmt, env, fresh2)
            task_val = env[task_local]
            done = fresh2()
            lines.append(f"  {done} = call i32 @kolt_clr_task_is_completed(i64 {task_val})")
            pend = fresh2()
            lines.append(f"  {pend} = icmp eq i32 {done}, 0")
            lines.append("  br i1 " + pend + ", label %await1.Register, label %await1.Completed")
            def emit_rest(env2):
                for stmt in stmts[ai + 1:]:
                    emit_stmt(stmt, env2, fresh2)
                return gen(returned, env2, fresh2)
            lines.append("await1.Completed:")
            env_c = dict(env)
            valc = fresh2()
            lines.append(f"  {valc} = call i32 @kolt_clr_task_result_i32(i64 {task_val})")
            relc = fresh2()
            lines.append(f"  {relc} = call i32 @kolt_clr_task_release(i64 {task_val})")
            env_c[await_name] = valc
            resc = emit_rest(env_c)
            token_store_i32(fresh2, 16, resc)
            lines.append("  br label %final_suspend")
            lines.append("await1.Register:")
            reg = fresh2()
            lines.append(f"  {reg} = call i32 @kolt_clr_task_register_continuation(i64 {task_val}, i8* %tok)")
            lines.append("  %s = call i8 @llvm.coro.suspend(token %save, i1 false)")
            lines.append("  switch i8 %s, label %suspend.exit [")
            lines.append("    i8 0, label %resume.after_suspend")
            lines.append("    i8 1, label %cleanup")
            lines.append("  ]")
            lines.append("resume.after_suspend:")
            env_r = dict(env)
            valr = fresh2()
            lines.append(f"  {valr} = call i32 @kolt_clr_task_result_i32(i64 {task_val})")
            relr = fresh2()
            lines.append(f"  {relr} = call i32 @kolt_clr_task_release(i64 {task_val})")
            env_r[await_name] = valr
            resr = emit_rest(env_r)
            token_store_i32(fresh2, 16, resr)
            lines.append("  br label %final_suspend")
            coro_final()
            lines.append("")
            if name not in internal_coro:
                sigin = ", ".join(f"i32 %{p}" for p, _t in params)
                callargs = ", ".join([f"i32 %{p}" for p, _t in params] + ["i8* %tok"])
                lines.append(f"define i8* @{name}({sigin}) {{")
                lines.append("entry:")
                lines.append("  %tok = call i8* @kolt_clr_token_create()")
                lines.append(f"  %h = call i8* @{name}.coro({callargs})")
                lines.append("  ret i8* %h")
                lines.append("}")
                lines.append("")
            continue
        if rtype == "Int" and report[name]["canSuspend"]:
            counter = [0]
            def fresh(counter=counter):
                counter[0] += 1
                return f"%v{counter[0]}"
            callee = returned[1]
            _cp, _cr, _cb = table[callee]
            sig = ", ".join([f"i32 %{p}" for p, _t in params] + ["i8* %tok"])
            lines.append(f"define i8* @{name}.coro({sig}) #4 {{")
            fresh = coro_begin(counter, 8)
            def fresh2(counter=counter):
                counter[0] += 1
                return f"%v{counter[0]}"
            env = {p: f"%{p}" for p, _t in params}
            operands = []
            for a in returned[2]:
                if a[0] != "var":
                    raise AssertionError("tail-call arg shape validated")
                operands.append(env[a[1]])
            typed = ", ".join([f"i32 {o}" for o in operands] + ["i8* %tok"])
            child = fresh2()
            lines.append(f"  {child} = call i8* @{callee}.coro({typed})")
            cdone = fresh2()
            lines.append(f"  {cdone} = call i1 @llvm.coro.done(i8* {child})")
            lines.append(f"  br i1 {cdone}, label %final.mark, label %suspend.child")
            lines.append("suspend.child:")
            lines.append("  %s = call i8 @llvm.coro.suspend(token %save, i1 false)")
            lines.append("  switch i8 %s, label %suspend.exit [")
            lines.append("    i8 0, label %resume.after_parent")
            lines.append("    i8 1, label %cleanup")
            lines.append("  ]")
            lines.append("resume.after_parent:")
            resv = token_load_i32(fresh2, 16)
            token_store_i32(fresh2, 16, resv)
            lines.append("  br label %final.mark")
            lines.append("final.mark:")
            token_store_i32(fresh2, 20, "1")
            lines.append("  br label %final_suspend")
            coro_final()
            lines.append("")
            sigin = ", ".join(f"i32 %{p}" for p, _t in params)
            callargs = ", ".join([f"i32 %{p}" for p, _t in params] + ["i8* %tok"])
            lines.append(f"define i8* @{name}({sigin}) {{")
            lines.append("entry:")
            lines.append("  %tok = call i8* @kolt_clr_token_create()")
            lines.append(f"  %h = call i8* @{name}.coro({callargs})")
            lines.append("  ret i8* %h")
            lines.append("}")
            lines.append("")
            continue
        counter = [0]
        def fresh(counter=counter):
            counter[0] += 1
            return f"%v{counter[0]}"
        env = {}
        if rtype == "Int":
            sig = ", ".join(f"i32 %{p}" for p, _t in params)
            for p, _t in params:
                env[p] = f"%{p}"
            lines.append(f"define i32 @{name}({sig}) {{")
        else:
            lines.append(f"define i64 @{name}() {{")
        lines.append("entry:")
        def gen(node, env=env, fresh=fresh):
            kind = node[0]
            if kind == "lit":
                return str(node[1])
            if kind == "var":
                return env[node[1]]
            if kind == "neg":
                operand = gen(node[1], env, fresh)
                dest = fresh()
                lines.append(f"  {dest} = sub i32 0, {operand}")
                return dest
            if kind == "bin":
                _, op, lhs, rhs = node
                left = gen(lhs, env, fresh)
                right = gen(rhs, env, fresh)
                dest = fresh()
                mnemonic = {"+": "add", "-": "sub", "*": "mul"}[op]
                lines.append(f"  {dest} = {mnemonic} i32 {left}, {right}")
                return dest
            if kind == "call":
                _, callee, args = node
                operands = [gen(a, env, fresh) for a in args]
                dest = fresh()
                typed = ", ".join(f"i32 {op}" for op in operands)
                lines.append(f"  {dest} = call i32 @{callee}({typed})")
                return dest
            raise AssertionError(kind)
        for lname, ltype, expr in stmts:
            if ltype == "OpaqueTask":
                dest = fresh()
                lines.append(f"  {dest} = call i64 @kolt_clr_reader_read_async()")
                env[lname] = dest
            elif expr[0] == "await":
                raise AssertionError("await in ordinary function")
            else:
                env[lname] = gen(expr)
        if rtype == "Int":
            value = gen(returned)
            lines.append(f"  ret i32 {value}")
        else:
            if returned[0] == "call_reader":
                dest = fresh()
                lines.append(f"  {dest} = call i64 @kolt_clr_reader_read_async()")
                value = dest
            elif returned[0] == "var":
                value = env[returned[1]]
            elif returned[0] == "opaque_zero":
                value = "0"
            else:
                raise AssertionError(returned)
            lines.append(f"  ret i64 {value}")
        lines.append("}")
        lines.append("")
    if any_coro:
        lines.append("attributes #0 = { argmemonly nounwind readonly }")
        lines.append("attributes #1 = { nounwind readnone }")
        lines.append("attributes #2 = { nounwind }")
        lines.append("attributes #3 = { argmemonly nounwind }")
        lines.append('attributes #4 = { "coroutine.presplit" }')
        lines.append("")
    return "\n".join(lines)

'''

i0 = src.index("def emit_ir(")
i1 = src.index("\ndef main(", i0)
src = src[:i0] + VALIDATE.strip("\n") + "\n\n" + EMIT + src[i1:]
old_main = "        report = infer_capability(funcs, graph)\n"
assert old_main in src
src = src.replace(old_main, old_main + "        validate_coro_shapes(funcs, graph, report)\n", 1)
open(P, "w", encoding="utf-8", newline="\n").write(src)
print("compiler built sha256=" + hashlib.sha256(src.encode()).hexdigest() + " size=" + str(len(src.encode())))
