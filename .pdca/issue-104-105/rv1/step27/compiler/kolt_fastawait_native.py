#!/usr/bin/env python3
"""Isolated Step 27 prototype: supported .kolt subset -> LLVM IR (text).

Successor of the accepted Step 25 (integer) and Step 26 (Task-obtain)
compilers, which are preserved unchanged; this is a separate file. It adds
exactly one expressive step: awaiting an already-obtained Reader task in a
normal Int function, and calling such a function from a direct Kolt caller.

Supported subset (everything else rejected exit 1, 'unsupported', no output):

  import InteropProbe.Reader                 # only supported import,
                                             # required for a Reader call
  fun NAME(p: Int, ...): Int {               # 0..8 Int params, or
  fun NAME(): OpaqueTask {                   # no params, Task-only form
      val t = Reader.ReadAsync()             # task local (OpaqueTask)
      val v = t.await()                      # await: marks NAME as
                                             # suspension-capable (below)
      val x = EXPR                           # Int local
      return EXPR                            # Int result, or task / 0
  }
  EXPR := arithmetic over i32 literals, Int params/locals, and calls to
          other Int functions defined in the same program (acyclic).
          An await node is allowed ONLY as a whole val initializer
          (``val v = t.await()``); Reader.ReadAsync() only as a whole
          task-local initializer or a whole OpaqueTask return operand.

Suspension capability (static, source-derived, no manual marking):
  directAwait[f]  = f contains a ``t.await()`` initializer;
  canSuspend[f]   = directAwait[f] OR canSuspend[g] for some callee g of f,
                    propagated to a fixpoint over the call graph.
  The ``suspend`` keyword itself is outside the subset (rejected): the
  capability is inferred from the await and its propagation, never from a
  per-function annotation written in the source. Task-only functions (no
  await, no suspending callee) stay canSuspend=false.

Capability is NOT an execution claim. This subset lowers an await to a
completed-only fast path in ordinary (non-coroutine) IR: call the bridge
is_completed query; if the task is not completed, call
@kolt_clr_pending_unsupported and trap (pending lowering is unsupported
here -- no continuation registration, no suspension/resume, no blocking
wait, no polling). If completed, extract the result through the bridge,
release the rooted handle (its last use), and continue on the ordinary
path. No llvm.coro intrinsics are emitted anywhere.

Binding: a Reader.ReadAsync() call node is emitted only when a metadata
descriptor produced by the inspector from the actual InteropProbe.dll
verifies InteropProbe.Reader.ReadAsync(): System.Threading.Tasks.Task<int>
(public static, 0 params, 0 generic params; resolved return TypeRef
Task`1 in System.Threading.Tasks with generic argument I4). The raw blob
coded index byte is assembly-local; identity is the resolved TypeRef.

Usage: kolt_fastawait_native.py <source.kolt> <out.ll>
         [--metadata <descriptor.json>] [--capability-report <report.json>]
On success writes the IR module (x86_64-pc-linux-gnu, LLVM 14 text form),
exit 0. Output written only after the whole program parsed, checked,
bound, and its call graph validated acyclic.
"""
import json
import os
import re
import sys

KEYWORDS = {
    "fun", "val", "var", "return", "suspend", "await", "import", "class",
    "object", "interface", "if", "else", "while", "for", "when", "try",
    "throw", "package", "public", "private", "internal", "open", "final",
    "inline", "external", "operator", "infix", "data", "sealed", "valof",
}
MAX_PARAMS = 8
MAX_LITERAL = 2147483647
EXPECTED_DESCRIPTOR = {
    "assemblyName": "InteropProbe",
    "type": "InteropProbe.Reader",
    "method": "ReadAsync",
    "isStatic": True,
    "genericParameterCount": 0,
    "returnTypeRefName": "Task`1",
    "returnTypeRefNamespace": "System.Threading.Tasks",
    "returnGenericArgElementType": "08",
    "returnCodedKind": 1,
}
ONLY_IMPORT = ["InteropProbe", "Reader"]

TOKEN_RE = re.compile(
    r"(?P<ws>\s+)"
    r"|(?P<num>[0-9]+)"
    r"|(?P<ident>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<punct>[(){}.,:=+\-*;<>])"
    r"|(?P<other>.)"
)


class Reject(Exception):
    pass


def tokenize(text, basename):
    toks = []
    for m in TOKEN_RE.finditer(text):
        kind, val = m.lastgroup, m.group()
        if kind == "ws":
            continue
        if kind == "other":
            raise Reject(
                f"unsupported character {val!r} at offset {m.start()} "
                f"in {basename}")
        toks.append((kind, val, m.start()))
    toks.append(("eof", "", len(text)))
    return toks


def contains_await(node):
    if node[0] == "await":
        return True
    for part in node[1:]:
        if isinstance(part, tuple) and contains_await(part):
            return True
        if isinstance(part, list):
            for item in part:
                if isinstance(item, tuple) and contains_await(item):
                    return True
    return False


def callees_of(node, acc):
    if node[0] == "call":
        acc.add(node[1])
        for arg in node[2]:
            callees_of(arg, acc)
        return
    for part in node[1:]:
        if isinstance(part, tuple):
            callees_of(part, acc)
        elif isinstance(part, list):
            for item in part:
                if isinstance(item, tuple):
                    callees_of(item, acc)


class Parser:
    def __init__(self, toks, basename):
        self.toks = toks
        self.i = 0
        self.basename = basename
        self.has_import = False
        self.saw_reader_call = False

    def peek(self):
        return self.toks[self.i]

    def peek2(self):
        return self.toks[min(self.i + 1, len(self.toks) - 1)]

    def next(self):
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def describe(self, tok):
        return tok[1] if tok[1] else "end of file"

    def is_punct(self, ch):
        tok = self.peek()
        return tok[0] == "punct" and tok[1] == ch

    def expect_punct(self, ch, what):
        if not self.is_punct(ch):
            raise Reject(
                f"unsupported syntax: expected {ch!r} {what}, "
                f"found {self.describe(self.peek())!r}")
        self.next()

    def expect_ident(self, what):
        tok = self.peek()
        if tok[0] != "ident":
            raise Reject(
                f"unsupported syntax: expected {what}, "
                f"found {self.describe(tok)!r}")
        self.next()
        return tok[1]

    def skip_semicolons(self):
        while self.is_punct(";"):
            self.next()

    # grammar -------------------------------------------------------
    def parse_program(self):
        self.skip_semicolons()
        if self.peek()[1] == "import":
            self.next()
            parts = [self.expect_ident("imported name")]
            while self.is_punct("."):
                self.next()
                parts.append(self.expect_ident("imported name segment"))
            if parts != ONLY_IMPORT:
                raise Reject(
                    f"unsupported import {'.'.join(parts)!r}: only the "
                    f"exact import InteropProbe.Reader is supported")
            self.has_import = True
            self.skip_semicolons()
        funcs = []
        while self.peek()[0] != "eof":
            funcs.append(self.parse_fun())
            self.skip_semicolons()
        if not funcs:
            raise Reject("unsupported program: no fun declaration")
        names = [f[0] for f in funcs]
        if len(set(names)) != len(names):
            raise Reject("unsupported program: duplicate function name")
        return funcs

    def parse_fun(self):
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: the 'suspend' modifier "
                         "is outside the subset; suspension capability "
                         "is inferred from await, not written manually")
        if self.peek()[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a 'fun' declaration, "
                f"found {self.describe(self.peek())!r}")
        self.next()
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: the 'suspend' modifier "
                         "is outside the subset")
        name = self.expect_ident("function name")
        if name in KEYWORDS:
            raise Reject(f"unsupported function name {name!r}")
        self.expect_punct("(", "starting the parameter list")
        params = []
        if not self.is_punct(")"):
            while True:
                pname = self.expect_ident("parameter name")
                if pname in KEYWORDS:
                    raise Reject(f"unsupported parameter name {pname!r}")
                if any(p == pname for p, _ in params):
                    raise Reject(f"duplicate parameter name {pname!r}")
                self.expect_punct(":", "before a parameter type")
                ptype = self.expect_ident("parameter type")
                if ptype not in ("Int", "OpaqueTask"):
                    raise Reject(
                        f"unsupported parameter type {ptype!r}: only "
                        f"'Int' and 'OpaqueTask' are supported")
                params.append((pname, ptype))
                if self.is_punct(","):
                    self.next()
                    continue
                break
        self.expect_punct(")", "ending the parameter list")
        self.expect_punct(":", "before the return type")
        rtype = self.expect_ident("return type")
        if self.is_punct("<"):
            raise Reject(
                f"unsupported return type {rtype!r} with generic "
                f"arguments: generic types are outside the subset")
        if rtype not in ("Int", "OpaqueTask"):
            raise Reject(f"unsupported return type {rtype!r}: only "
                         f"'Int' and 'OpaqueTask' results are supported")
        self.expect_punct("{", "starting the function body")
        body = self.parse_body(params, rtype)
        self.skip_semicolons()
        return (name, params, rtype, body)

    def parse_body(self, params, rtype):
        if rtype == "OpaqueTask":
            if params:
                raise Reject("unsupported signature: an OpaqueTask "
                             "function takes no parameters in this subset")
            env = {}  # name -> 'Int' | 'OpaqueTask'
        else:
            if any(t != "Int" for _, t in params):
                raise Reject("unsupported signature: OpaqueTask "
                             "parameters are outside the subset")
            if len(params) > MAX_PARAMS:
                raise Reject(f"unsupported signature: more than "
                             f"{MAX_PARAMS} parameters")
            env = {p: "Int" for p, _ in params}
        stmts = []
        returned = None
        while True:
            self.skip_semicolons()
            tok = self.peek()
            if tok[0] == "punct" and tok[1] == "}":
                self.next()
                if returned is None:
                    raise Reject("unsupported body: missing 'return'")
                break
            if returned is not None:
                raise Reject("unsupported body: statements after 'return'")
            if tok[1] in ("val", "var"):
                self.next()
                lname = self.expect_ident("local name")
                if lname in KEYWORDS:
                    raise Reject(f"unsupported local name {lname!r}")
                if lname in env:
                    raise Reject(f"duplicate or shadowing name "
                                 f"{lname!r} is unsupported")
                self.expect_punct("=", "in a local declaration")
                stmt = self.parse_initializer(env)
                env[lname] = stmt[0]
                stmts.append((lname,) + stmt)
                continue
            if tok[1] == "return":
                self.next()
                returned = self.parse_return(env, rtype)
                continue
            raise Reject(
                f"unsupported statement starting with "
                f"{self.describe(tok)!r}: only 'val'/'var' locals and "
                f"a final 'return' are supported")
        return (stmts, returned)

    def at_reader_call(self):
        return (self.peek()[0] == "ident" and self.peek()[1] == "Reader"
                and self.peek2()[1] == ".")

    def parse_reader_call(self):
        self.next()  # Reader
        self.next()  # .
        member = self.expect_ident("member name after 'Reader.'")
        if member != "ReadAsync":
            raise Reject(
                f"unsupported member {member!r} of Reader: only the "
                f"exact bound declaration Reader.ReadAsync() is supported")
        self.expect_punct("(", "starting the ReadAsync argument list")
        if not self.is_punct(")"):
            raise Reject("unsupported call: Reader.ReadAsync() takes "
                         "no arguments in the exact declaration")
        self.next()
        self.saw_reader_call = True
        return ("call_reader",)

    def parse_initializer(self, env):
        # Reader.ReadAsync() as a whole initializer -> OpaqueTask local.
        if self.at_reader_call():
            self.parse_reader_call()
            return ("OpaqueTask", ("call_reader",))
        # task.await() as a whole initializer -> Int local.
        tok = self.peek()
        if (tok[0] == "ident" and env.get(tok[1]) == "OpaqueTask"
                and self.peek2()[1] == "."):
            self.next()
            self.next()
            member = self.expect_ident("member name after the task local")
            if member != "await":
                raise Reject(
                    f"unsupported member {member!r} of a task local: "
                    f"only await() is supported")
            self.expect_punct("(", "starting the await argument list")
            if not self.is_punct(")"):
                raise Reject("unsupported await: await() takes no "
                             "arguments in this subset")
            self.next()
            return ("Int", ("await", tok[1]))
        node = self.parse_expr(env)
        return ("Int", node)

    def parse_task_operand(self, env, what):
        tok = self.peek()
        if tok[0] == "num":
            self.next()
            if tok[1] != "0":
                raise Reject(
                    f"unsupported {what}: the only OpaqueTask literal "
                    f"is 0 (null handle), found {tok[1]}")
            return ("opaque_zero",)
        if tok[0] == "ident" and tok[1] == "Reader":
            if not self.at_reader_call():
                raise Reject("unsupported expression: qualified call "
                             "must be Reader.ReadAsync()")
            return self.parse_reader_call()
        if tok[0] == "ident" and tok[1] not in KEYWORDS:
            self.next()
            if self.is_punct("."):
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{tok[1]!r} (e.g. await) is outside the OpaqueTask "
                    f"return subset")
            if self.is_punct("("):
                raise Reject(
                    f"unsupported construct: call of {tok[1]!r} is "
                    f"outside the subset")
            if env.get(tok[1]) != "OpaqueTask":
                raise Reject(f"unsupported name {tok[1]!r}: not an "
                             f"earlier OpaqueTask local")
            return ("var", tok[1])
        raise Reject(
            f"unsupported {what} starting with "
            f"{self.describe(tok)!r}: only Reader.ReadAsync(), an "
            f"earlier task local, or 0 are supported")

    def parse_return(self, env, rtype):
        if rtype == "OpaqueTask":
            return self.parse_task_operand(env, "return expression")
        node = self.parse_expr(env)
        if contains_await(node):
            raise Reject("unsupported return: await is supported only "
                         "as a whole val initializer in this subset")
        return node

    # integer expressions -------------------------------------------
    def parse_expr(self, env):
        node = self.parse_term(env)
        while self.peek()[0] == "punct" and self.peek()[1] in "+-":
            op = self.next()[1]
            rhs = self.parse_term(env)
            node = ("bin", op, node, rhs)
        return node

    def parse_term(self, env):
        node = self.parse_factor(env)
        while self.is_punct("*"):
            self.next()
            rhs = self.parse_factor(env)
            node = ("bin", "*", node, rhs)
        return node

    def parse_factor(self, env):
        tok = self.peek()
        if tok[0] == "punct" and tok[1] == "-":
            self.next()
            return ("neg", self.parse_factor(env))
        if tok[0] == "punct" and tok[1] == "+":
            self.next()
            return self.parse_factor(env)
        if tok[0] == "punct" and tok[1] == "(":
            self.next()
            node = self.parse_expr(env)
            self.expect_punct(")", "closing a parenthesised expression")
            return node
        if tok[0] == "num":
            self.next()
            value = int(tok[1])
            if value > MAX_LITERAL:
                raise Reject(f"unsupported integer literal {tok[1]}: "
                             f"outside i32 range 0..{MAX_LITERAL}")
            return ("lit", value)
        if tok[0] == "ident":
            name = tok[1]
            if name in KEYWORDS:
                raise Reject(f"unsupported construct {name!r} in an "
                             f"expression")
            self.next()
            if self.is_punct("."):
                # member access in a general Int expression: only the
                # whole-initializer await form is supported, handled in
                # parse_initializer; anything reaching here rejects.
                if env.get(name) == "OpaqueTask":
                    raise Reject(
                        "unsupported construct: await is supported only "
                        "as a whole val initializer ('val v = "
                        "t.await()') in this subset")
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{name!r} (e.g. await) is outside the subset")
            if self.is_punct("("):
                self.next()
                args = []
                if not self.is_punct(")"):
                    while True:
                        args.append(self.parse_expr(env))
                        if self.is_punct(","):
                            self.next()
                            continue
                        break
                self.expect_punct(")", "ending the argument list")
                for a in args:
                    if contains_await(a):
                        raise Reject("unsupported construct: await "
                                     "inside a call argument is outside "
                                     "the subset")
                return ("call", name, args)
            if self.is_punct("<"):
                raise Reject(
                    f"unsupported construct: generic arguments after "
                    f"{name!r} are outside the subset")
            if name not in env:
                raise Reject(f"unsupported name {name!r}: not a "
                             f"parameter or an earlier local")
            if env[name] != "Int":
                raise Reject(f"unsupported name {name!r}: an OpaqueTask "
                             f"local used as an Int is outside the subset")
            return ("var", name)
        raise Reject(
            f"unsupported expression starting with "
            f"{self.describe(tok)!r}")


def validate_calls(funcs):
    table = {name: (params, rtype) for name, params, rtype, _ in funcs}
    graph = {}
    for name, params, rtype, (stmts, returned) in funcs:
        acc = set()
        for _lname, ltype, expr in stmts:
            if ltype == "Int":
                callees_of(expr, acc)
        if rtype == "Int":
            callees_of(returned, acc)
        for callee in acc:
            if callee not in table:
                raise Reject(f"unsupported call: {callee!r} is not a "
                             f"function defined in this program")
            cparams, crtype = table[callee]
            if crtype != "Int":
                raise Reject(f"unsupported call: {callee!r} does not "
                             f"return Int in this subset")
        # arity check per call node
        def check(node):
            if node[0] == "call":
                cparams, _ = table[node[1]]
                if len(node[2]) != len(cparams):
                    raise Reject(
                        f"unsupported call: {node[1]!r} takes "
                        f"{len(cparams)} argument(s), found "
                        f"{len(node[2])}")
                for a in node[2]:
                    check(a)
                return
            for part in node[1:]:
                if isinstance(part, tuple):
                    check(part)
                elif isinstance(part, list):
                    for it in part:
                        if isinstance(it, tuple):
                            check(it)
        for _lname, ltype, expr in stmts:
            if ltype == "Int":
                check(expr)
        if rtype == "Int":
            check(returned)
        graph[name] = acc
    # acyclicity (DFS)
    state = {}

    def visit(n, stack):
        state[n] = 1
        for g in graph.get(n, ()):
            if state.get(g) == 1:
                raise Reject("unsupported call graph: cycle through "
                             f"{g!r} is outside the subset")
            if state.get(g, 0) == 0:
                visit(g, stack + [g])
        state[n] = 2

    for n in graph:
        if state.get(n, 0) == 0:
            visit(n, [n])
    return graph


def infer_capability(funcs, graph):
    direct = {}
    for name, _params, _rtype, (stmts, _ret) in funcs:
        direct[name] = any(
            expr[0] == "await" for _l, _t, expr in stmts)
    can = dict(direct)
    changed = True
    while changed:
        changed = False
        for name in can:
            if not can[name] and any(can.get(g) for g in graph.get(name, ())):
                can[name] = True
                changed = True
    report = {}
    for name, _params, rtype, _body in funcs:
        callees = sorted(graph.get(name, ()))
        if direct[name]:
            reason = ("direct: contains 'val v = t.await()' on a "
                      "Reader.ReadAsync() task local")
        elif can[name]:
            culprit = next(g for g in callees if can.get(g))
            reason = f"propagated: calls suspension-capable {culprit!r}"
        else:
            reason = "none: no await and no suspension-capable callee"
        report[name] = {
            "returnType": rtype,
            "directAwait": direct[name],
            "callees": callees,
            "canSuspend": can[name],
            "reason": reason,
        }
    return report


def check_metadata(descriptor, saw_call):
    if not saw_call:
        return
    if descriptor is None:
        raise Reject(
            "unsupported: Reader.ReadAsync() call requires a verified "
            "CLR metadata descriptor (--metadata) for the exact "
            "declaration InteropProbe.Reader.ReadAsync(): Task<int>")
    for key, expected in EXPECTED_DESCRIPTOR.items():
        actual = descriptor.get(key)
        if isinstance(expected, str) and isinstance(actual, str):
            ok = actual.lower() == expected.lower()
        else:
            ok = actual == expected
        if not ok:
            raise Reject(
                f"unsupported: metadata descriptor mismatch for {key}: "
                f"expected {expected!r}, found {actual!r}; the call "
                f"binds only to the exact verified declaration")
    blob = descriptor.get("signatureBlobHex")
    blob_ok = (
        isinstance(blob, str)
        and re.fullmatch(r"[0-9a-fA-F]{14}", blob or "") is not None
        and blob[:8].lower() == "00001512"
        and blob[10:].lower() == "0108"
        and (int(blob[8:10], 16) & 3) == 1
        and descriptor.get("returnTypeRefRow") == (int(blob[8:10], 16) >> 2)
    )
    if not blob_ok:
        raise Reject(
            f"unsupported: metadata descriptor mismatch for "
            f"signatureBlobHex structure: found {blob!r}; expected "
            f"GENERICINST CLASS TypeRef Task`1, 1 generic arg, I4")


def emit_ir(funcs, report, basename):
    lines = []
    lines.append("; ModuleID = 'kolt-step27.fastawait'")
    lines.append(f"; generated by isolated kolt_fastawait_native.py "
                 f"from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b in funcs:
        rep = report[name]
        lines.append(
            f"; kolt.step27.capability {name}: "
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
    if any_reader:
        lines.append("declare i64 @kolt_clr_reader_read_async()")
    if any_await:
        lines.append("declare i32 @kolt_clr_task_is_completed(i64)")
        lines.append("declare i32 @kolt_clr_task_result_i32(i64)")
        lines.append("declare i32 @kolt_clr_task_release(i64)")
        lines.append("declare void @kolt_clr_pending_unsupported(i64)")
    if any_reader or any_await:
        lines.append("")

    for name, params, rtype, (stmts, returned) in funcs:
        counter = [0]
        await_counter = [0]

        def fresh():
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

        def gen(node):
            kind = node[0]
            if kind == "lit":
                return str(node[1])
            if kind == "var":
                return env[node[1]]
            if kind == "neg":
                operand = gen(node[1])
                dest = fresh()
                lines.append(f"  {dest} = sub i32 0, {operand}")
                return dest
            if kind == "bin":
                _, op, lhs, rhs = node
                left = gen(lhs)
                right = gen(rhs)
                dest = fresh()
                mnemonic = {"+": "add", "-": "sub", "*": "mul"}[op]
                lines.append(f"  {dest} = {mnemonic} i32 {left}, {right}")
                return dest
            if kind == "call":
                _, callee, args = node
                operands = [gen(a) for a in args]
                dest = fresh()
                typed = ", ".join(f"i32 {op}" for op in operands)
                lines.append(
                    f"  {dest} = call i32 @{callee}({typed})")
                return dest
            raise AssertionError(kind)

        def gen_await(task_node):
            # task_node is ('await', task_local_name); env holds its i64.
            task_val = env[task_node[1]]
            await_counter[0] += 1
            n = await_counter[0]
            done = fresh()
            valdest = fresh()
            lines.append(
                f"  {done} = call i32 @kolt_clr_task_is_completed(i64 {task_val})")
            pend = fresh()
            lines.append(f"  {pend} = icmp eq i32 {done}, 0")
            lines.append(
                f"  br i1 {pend}, label %await{n}.Pending, "
                f"label %await{n}.Completed")
            lines.append(f"await{n}.Completed:")
            lines.append(
                f"  {valdest} = call i32 @kolt_clr_task_result_i32(i64 {task_val})")
            rel = fresh()
            # Last use of the rooted handle is the extraction above;
            # release exactly once, then continue on the ordinary path
            # with the extracted i32 value.
            lines.append(
                f"  {rel} = call i32 @kolt_clr_task_release(i64 {task_val})")
            lines.append(f"  br label %await{n}.Done")
            lines.append(f"await{n}.Pending:")
            lines.append(
                f"  call void @kolt_clr_pending_unsupported(i64 {task_val})")
            lines.append("  unreachable")
            lines.append(f"await{n}.Done:")
            return valdest

        for lname, ltype, expr in stmts:
            if ltype == "OpaqueTask":
                dest = fresh()
                lines.append(
                    f"  {dest} = call i64 @kolt_clr_reader_read_async()")
                env[lname] = dest
            elif expr[0] == "await":
                env[lname] = gen_await(expr)
            else:
                env[lname] = gen(expr)
        if rtype == "Int":
            value = gen(returned)
            lines.append(f"  ret i32 {value}")
        else:
            if returned[0] == "call_reader":
                dest = fresh()
                lines.append(
                    f"  {dest} = call i64 @kolt_clr_reader_read_async()")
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
    return "\n".join(lines)


def main(argv):
    descriptor = None
    report_path = None
    args = list(argv[1:])
    if len(args) < 2:
        print("usage: kolt_fastawait_native.py <source.kolt> <out.ll> "
              "[--metadata <descriptor.json>] "
              "[--capability-report <report.json>]", file=sys.stderr)
        return 2
    src, out = args[0], args[1]
    rest = args[2:]
    while rest:
        if len(rest) >= 2 and rest[0] == "--metadata":
            try:
                with open(rest[1], encoding="utf-8") as fh:
                    descriptor = json.load(fh)
            except (OSError, ValueError) as e:
                print(f"error: unsupported metadata descriptor: {e}",
                      file=sys.stderr)
                return 1
            rest = rest[2:]
        elif len(rest) >= 2 and rest[0] == "--capability-report":
            report_path = rest[1]
            rest = rest[2:]
        else:
            print("usage: kolt_fastawait_native.py <source.kolt> "
                  "<out.ll> [--metadata <descriptor.json>] "
                  "[--capability-report <report.json>]",
                  file=sys.stderr)
            return 2
    basename = os.path.basename(src)
    try:
        with open(src, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        print(f"error: cannot read source: {e}", file=sys.stderr)
        return 1
    try:
        parser = Parser(tokenize(text, basename), basename)
        funcs = parser.parse_program()
        if parser.saw_reader_call and not parser.has_import:
            raise Reject(
                "unsupported: Reader.ReadAsync() requires the exact "
                "import InteropProbe.Reader")
        check_metadata(descriptor, parser.saw_reader_call)
        graph = validate_calls(funcs)
        report = infer_capability(funcs, graph)
        ir = emit_ir(funcs, report, basename)
    except Reject as e:
        print(f"error: {e} (in {basename})", file=sys.stderr)
        return 1
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ir)
    if report_path is not None:
        rparent = os.path.dirname(os.path.abspath(report_path))
        os.makedirs(rparent, exist_ok=True)
        payload = {
            "source": basename,
            "functions": report,
        }
        with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
