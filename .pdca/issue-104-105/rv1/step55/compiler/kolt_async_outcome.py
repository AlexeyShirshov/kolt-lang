#!/usr/bin/env python3
"""Isolated Step 32 prototype: supported .kolt subset -> LLVM IR (text).

Successor of the accepted Step 31 fault compiler, preserved
unchanged; this is a separate file. It retains the single
synchronized claim point (completion path @kolt_resume_token vs yield
acknowledgement @kolt_token_ack_yield, one cmpxchg, resume exactly
once only after both seq_cst flags), the Step 29 in-coroutine
OS-thread probes, and the Step 31 fault branch, and adds exactly one
expressive step for the cancellation path: the resume segment first
queries kolt_clr_task_is_canceled, before the already-retained
kolt_clr_task_is_faulted query and before ANY result extraction. On
the success branch it extracts the result and computes seed+value as
before, storing fault_kind=0/fault_code=0/cancel_flag=0 (+72/+76/+80).
On the fault branch (retained Step 31) it NEVER calls the result
extraction (no Task.Result access, so no managed exception can
unwind through the C ABI): it calls kolt_clr_task_fault_code (the
managed callback reads the task's stored exception and returns a
deterministic code without throwing), releases the rooted handle,
and stores the terminal fault outcome result=-987654321,
fault_kind=2, fault_code=<mapped code>. On the cancel branch it
likewise NEVER calls the result extraction: it calls
kolt_clr_task_cancel_code (the managed callback reads only the
task's Status/IsCanceled and returns a deterministic code without
throwing), releases the rooted handle exactly once, and stores the
terminal canceled outcome result=-987654322, fault_kind=3 (the +72
outcome-kind field), fault_code=<cancel code, 32031 for the
controlled fixture cancellation>, cancel_flag=1 (+80); the
seed+value computation is not performed on either non-success
branch, so no false integer result such as 42 can appear. Only the
after-ack ordering is exercised by the step-32 host (ack proven
before the fixture cancels the same task, and the task's terminal
Canceled status observed before the continuation runs); no
migration, other-ordering, race, late-teardown, ABA or GC-stress
claim is made.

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

Pending-await lowering (the Step 28 change, retained): a direct-await function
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
by the lowering. Early/inline completion is handled by the claim
protocol, not by resuming a running frame: the completion entry
@kolt_resume_token (plain C ABI) first checks the bridge retired
registry without dereferencing the token, then seq_cst-stores the
outcome-ready flag (+32), fences, and calls the single internal claim
function @kolt_token_try_claim_resume; the ack entry
@kolt_token_ack_yield does the symmetric seq_cst store of the
yield-acked flag (+36) and calls the same claim function. The claim
function loads both flags seq_cst; if either is unset it records a
deferred trace (stage 4 for the completion path, 5 for the ack path)
and publishes outcome=1 (deferred) with dummy payload 0 on the
separate out-channels without touching the frame. If both are set it performs the module's only cmpxchg on the
claim count (+24, 0->1): the single winner records the claim origin
(+40: 1 completion, 2 ack), sets the resume count (+44), traces stage
6, coro.resume's the child frame, then coro.resume's the waiting
propagated parent when present, and returns the token result; a loser
traces stage 9 and returns the result without re-entering the frame.
Because each entry stores its own flag (seq_cst) before loading the
other flag (seq_cst, separated by a seq_cst fence), at least one side
observes both flags set once both have arrived, so no wakeup is lost;
the seq_cst cmpxchg makes the successful claim single. A propagated
(non-direct) suspension-capable function is supported only in the
documented whole-return tail-call shape: its ramp starts the
direct-await child with the same token, suspends itself if the child
is not done, and on resume republishes the token result and marks the
token done before its final suspend. Token layout (compiler-internal
native ABI, 88 bytes, zeroed by the bridge token_create): +0 child
frame handle, +8 parent frame handle, +16 i32 result, +20 i32 done,
+24 i32 claim count, +28 i32 child-done-after-resume, +32 i32
outcome-ready, +36 i32 yield-acked, +40 i32 claim origin, +44 i32
resume count, +48.. step-29 probe fields, +72 outcome-kind (0 success /
2 faulted / 3 canceled; named fault-kind in the bridge trace for the
retained success/fault fields), +76 outcome-code (fault code on the
fault branch, cancel code on the cancel branch), +80 cancel-flag
(step 32: 1 exactly on the canceled branch). The Kolt subset here admits
at most one await per function and a single propagated tail-call
parent (the host entry); other suspension shapes are rejected exit 1.
Step 39 corrective (n=2): the exported completion/ack entries take
the host-presented generation-aware opaque handle (still carried
as i8*). Their first action resolves it through the bridge
(kolt_clr_token_resolve_handle): only a live record whose
generation equals the presented generation yields the struct
pointer; any mismatch (former token after natural pool-slot
reuse, retired token, unknown handle) traces stage 13 and
publishes outcome=2 (retired) with dummy payload 0 before ownership,
token-field or frame access.
The internal claim protocol, ramp and resume segments are
unchanged and operate on the resolved struct pointer.

Step 55: the exported completion/ack entries take two separate out-channels,
``i32* payload_out`` and ``i32* outcome_out``, assigned on EVERY path before
return (entry stores payload=0/outcome=2 first; the claim point overwrites
with outcome=1/payload=0 on deferred and outcome=0/payload=token-result on a
published claim). Outcome codes: 0 = result published in payload_out,
1 = deferred (no result, operation not terminated), 2 = retired refusal
(no result published). No consumer classifies by the numeric payload: the
former deferred/retired sentinel values are ordinary successful payloads.

Scope of the synchronization claim: the controlled orderings exercised
by the retained hosts only (the step-30 completion orderings, strictly
before ack / strictly after ack / inline during registration, and the
step-32 after-ack cancellation ordering). General completion /
cancellation / release races outside those orders are not claimed.

Binding: a Reader.ReadAsync() call node is emitted only when a metadata
descriptor produced by the inspector from the actual InteropProbe.dll
verifies InteropProbe.Reader.ReadAsync(): System.Threading.Tasks.Task<int>
(public static, 0 params, 0 generic params; resolved return TypeRef
Task`1 in System.Threading.Tasks with generic argument I4). The raw blob
coded index byte is assembly-local; identity is the resolved TypeRef.

Usage: kolt_cancel_native.py <source.kolt> <out.ll>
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


def validate_coro_shapes(funcs, graph, report):
    propagated = []
    for name, _params, rtype, (stmts, returned) in funcs:
        awaits = [i for i, (_l, _t, e) in enumerate(stmts) if e[0] == "await"]
        if len(awaits) > 1:
            raise Reject(
                f"unsupported: more than one await in {name!r} is outside "
                f"the Step 32 subset (single pending await only)")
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
                    f"Step 32 subset (the await itself is the only "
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
            "function is outside the Step 32 subset")
    for name in propagated:
        for other, callees in graph.items():
            if other != name and name in callees:
                raise Reject(
                    f"unsupported: propagated function {name!r} called by "
                    f"{other!r} is outside the subset (it is the host "
                    f"entry, not an internal callee)")
    return propagated

def emit_ir(funcs, report, basename):
    lines = []
    lines.append("; ModuleID = 'kolt-step55.asyncoutcome'")
    lines.append(f"; generated by isolated kolt_migration_native.py "
                 f"from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    for name, _p, _r, _b in funcs:
        rep = report[name]
        lines.append(
            f"; kolt.step30.capability {name}: "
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
        lines.append("declare i32 @kolt_clr_task_is_faulted(i64)")
        lines.append("declare i32 @kolt_clr_task_fault_code(i64)")
        lines.append("declare i32 @kolt_clr_task_is_canceled(i64)")
        lines.append("declare i32 @kolt_clr_task_cancel_code(i64)")
        lines.append("declare i32 @kolt_clr_task_release(i64)")
        lines.append("declare i32 @kolt_clr_task_register_continuation(i64, i8*)")
        lines.append("declare i8* @kolt_clr_token_create()")
        lines.append("declare void @kolt_clr_resume_trace(i32, i8*)")
        lines.append("declare i1 @kolt_clr_token_is_retired(i8*)")
        lines.append("declare void @kolt_clr_token_retired_trace(i8*, i32)")
        lines.append("declare i32 @kolt_clr_token_ownership_try_resume(i8*)")
        lines.append("declare void @kolt_clr_token_ownership_refused_trace(i8*)")
        lines.append("declare i32 @kolt_clr_token_ownership_release_resume(i8*)")
        lines.append("declare i8* @kolt_clr_token_resolve_handle(i8*)")
        lines.append("declare void @kolt_clr_token_stale_trace(i8*)")
        lines.append("declare void @kolt_clr_coro_probe_before(i8*)")
        lines.append("declare void @kolt_clr_coro_probe_after(i8*)")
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
        lines.append("; Single synchronized claim point (step 30): the ONLY cmpxchg on")
        lines.append("; token+24 in this module lives in @kolt_token_try_claim_resume.")
        lines.append("; Both entries seq_cst-store their own flag (+32 outcome / +36 ack),")
        lines.append("; fence seq_cst, then call it. It loads both flags seq_cst: unless")
        lines.append("; BOTH are set it traces deferred (4=completion, 5=ack) and returns")
        lines.append("; outcome=1/dummy payload 0 on the out-channels, without touching any frame. The cmpxchg winner (origin")
        lines.append("; 1=completion path, 2=ack path) traces stage 6, resumes child (+0)")
        lines.append("; then parent (+8), traces 2/3 and returns token result (+16); a")
        lines.append("; loser traces 9. Retired tokens are refused BEFORE any dereference")
        lines.append("; by both entries via the bridge registry (stage 10, return")
        lines.append("; outcome=2/dummy payload 0). Trace stages via bridge: 1=completion-enter")
        lines.append("; 2=after-child 3=exit 4=deferred-completion 5=deferred-ack")
        lines.append("; 6=claimed 9=refused-already-claimed 10=retired 11=ack-enter.")
        lines.append("define internal void @kolt_token_try_claim_resume(i8* %tok, i32 %origin, i32* %payload.out, i32* %outcome.out) {")
        lines.append("entry:")
        lines.append("  %op = getelementptr inbounds i8, i8* %tok, i64 32")
        lines.append("  %oq = bitcast i8* %op to i32*")
        lines.append("  %outcome = load atomic i32, i32* %oq seq_cst, align 4")
        lines.append("  %yp = getelementptr inbounds i8, i8* %tok, i64 36")
        lines.append("  %yq = bitcast i8* %yp to i32*")
        lines.append("  %acked = load atomic i32, i32* %yq seq_cst, align 4")
        lines.append("  %has.outcome = icmp ne i32 %outcome, 0")
        lines.append("  br i1 %has.outcome, label %check.ack, label %deferred")
        lines.append("check.ack:")
        lines.append("  %has.ack = icmp ne i32 %acked, 0")
        lines.append("  br i1 %has.ack, label %both, label %deferred")
        lines.append("deferred:")
        lines.append("  %is.completion = icmp eq i32 %origin, 1")
        lines.append("  br i1 %is.completion, label %deferred.completion, label %deferred.ack")
        lines.append("deferred.completion:")
        lines.append("  call void @kolt_clr_resume_trace(i32 4, i8* %tok)")
        lines.append("  br label %ret.deferred")
        lines.append("deferred.ack:")
        lines.append("  call void @kolt_clr_resume_trace(i32 5, i8* %tok)")
        lines.append("  br label %ret.deferred")
        lines.append("ret.deferred:")
        lines.append("  store i32 0, i32* %payload.out, align 4")
        lines.append("  store i32 1, i32* %outcome.out, align 4")
        lines.append("  ret void")
        lines.append("both:")
        lines.append("  %rcp = getelementptr inbounds i8, i8* %tok, i64 24")
        lines.append("  %rcq = bitcast i8* %rcp to i32*")
        lines.append("  %cas = cmpxchg i32* %rcq, i32 0, i32 1 seq_cst seq_cst, align 4")
        lines.append("  %old = extractvalue { i32, i1 } %cas, 0")
        lines.append("  %won = icmp eq i32 %old, 0")
        lines.append("  br i1 %won, label %claimed, label %refused")
        lines.append("refused:")
        lines.append("  call void @kolt_clr_resume_trace(i32 9, i8* %tok)")
        lines.append("  br label %finish.result")
        lines.append("claimed:")
        lines.append("  %ogp = getelementptr inbounds i8, i8* %tok, i64 40")
        lines.append("  %ogq = bitcast i8* %ogp to i32*")
        lines.append("  store i32 %origin, i32* %ogq, align 4")
        lines.append("  %rup = getelementptr inbounds i8, i8* %tok, i64 44")
        lines.append("  %ruq = bitcast i8* %rup to i32*")
        lines.append("  store i32 1, i32* %ruq, align 4")
        lines.append("  call void @kolt_clr_resume_trace(i32 6, i8* %tok)")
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
        lines.append("  br i1 %hasp, label %check.parent, label %finish.exit")
        lines.append("check.parent:")
        lines.append("  %pd0 = call i1 @llvm.coro.done(i8* %parent)")
        lines.append("  br i1 %pd0, label %finish.exit, label %do.resume.parent")
        lines.append("do.resume.parent:")
        lines.append("  call void @llvm.coro.resume(i8* %parent)")
        lines.append("  br label %finish.exit")
        lines.append("finish.exit:")
        lines.append("  call void @kolt_clr_resume_trace(i32 3, i8* %tok)")
        lines.append("  ; step36: claimed resume finished using the frame; release")
        lines.append("  ; bridge ownership (HELD->DONE, wakes a waiting teardown)")
        lines.append("  %ownrel = call i32 @kolt_clr_token_ownership_release_resume(i8* %tok)")
        lines.append("  br label %finish.result")
        lines.append("finish.result:")
        lines.append("  %resp = getelementptr inbounds i8, i8* %tok, i64 16")
        lines.append("  %resq = bitcast i8* %resp to i32*")
        lines.append("  %res = load i32, i32* %resq, align 4")
        lines.append("  store i32 %res, i32* %payload.out, align 4")
        lines.append("  store i32 0, i32* %outcome.out, align 4")
        lines.append("  ret void")
        lines.append("}")
        lines.append("")
        lines.append("; exported C ABI completion entry (step36 ownership-first):")
        lines.append("; FIRST call the bridge ownership gate by token pointer value")
        lines.append("; (no token getelementptr/load before it): acquired (1) or")
        lines.append("; pass-to-claim-guard (2) proceed live; teardown-closed (0)")
        lines.append("; traces stage 12 and publishes outcome=2; unknown/retired (-1)")
        lines.append("; traces stage 10 and publishes outcome=2. Then publish outcome")
        lines.append("; and claim via the single cmpxchg point.")
        lines.append("define void @kolt_resume_token(i8* %hnd, i32* %payload.out, i32* %outcome.out) {")
        lines.append("entry:")
        lines.append("  store i32 0, i32* %payload.out, align 4")
        lines.append("  store i32 2, i32* %outcome.out, align 4")
        lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")
        lines.append("  %resolve.bad = icmp eq i8* %tok, null")
        lines.append("  br i1 %resolve.bad, label %stale.gen, label %live.check")
        lines.append("stale.gen:")
        lines.append("  call void @kolt_clr_token_stale_trace(i8* %hnd)")
        lines.append("  ret void")
        lines.append("live.check:")
        lines.append("  %own = call i32 @kolt_clr_token_ownership_try_resume(i8* %tok)")
        lines.append("  %acq = icmp eq i32 %own, 1")
        lines.append("  br i1 %acq, label %live, label %own.check.done")
        lines.append("own.check.done:")
        lines.append("  %done2 = icmp eq i32 %own, 2")
        lines.append("  br i1 %done2, label %live, label %own.check.closed")
        lines.append("own.check.closed:")
        lines.append("  %closed = icmp eq i32 %own, 0")
        lines.append("  br i1 %closed, label %own.refused.closed, label %is.retired")
        lines.append("own.refused.closed:")
        lines.append("  call void @kolt_clr_token_ownership_refused_trace(i8* %tok)")
        lines.append("  ret void")
        lines.append("is.retired:")
        lines.append("  call void @kolt_clr_token_retired_trace(i8* %tok, i32 1)")
        lines.append("  ret void")
        lines.append("live:")
        lines.append("  call void @kolt_clr_resume_trace(i32 1, i8* %tok)")
        lines.append("  %op = getelementptr inbounds i8, i8* %tok, i64 32")
        lines.append("  %oq = bitcast i8* %op to i32*")
        lines.append("  store atomic i32 1, i32* %oq seq_cst, align 4")
        lines.append("  fence seq_cst")
        lines.append("  call void @kolt_token_try_claim_resume(i8* %tok, i32 1, i32* %payload.out, i32* %outcome.out)")
        lines.append("  ret void")
        lines.append("}")
        lines.append("")
        lines.append("; exported C ABI acknowledgement entry: publish yield ack, then claim.")
        lines.append("define void @kolt_token_ack_yield(i8* %hnd, i32* %payload.out, i32* %outcome.out) {")
        lines.append("entry:")
        lines.append("  store i32 0, i32* %payload.out, align 4")
        lines.append("  store i32 2, i32* %outcome.out, align 4")
        lines.append("  %tok = call i8* @kolt_clr_token_resolve_handle(i8* %hnd)")
        lines.append("  %resolve.bad = icmp eq i8* %tok, null")
        lines.append("  br i1 %resolve.bad, label %stale.gen, label %live.check")
        lines.append("stale.gen:")
        lines.append("  call void @kolt_clr_token_stale_trace(i8* %hnd)")
        lines.append("  ret void")
        lines.append("live.check:")
        lines.append("  %retired = call i1 @kolt_clr_token_is_retired(i8* %tok)")
        lines.append("  br i1 %retired, label %is.retired, label %live")
        lines.append("is.retired:")
        lines.append("  call void @kolt_clr_token_retired_trace(i8* %tok, i32 2)")
        lines.append("  ret void")
        lines.append("live:")
        lines.append("  call void @kolt_clr_resume_trace(i32 11, i8* %tok)")
        lines.append("  %yp = getelementptr inbounds i8, i8* %tok, i64 36")
        lines.append("  %yq = bitcast i8* %yp to i32*")
        lines.append("  store atomic i32 1, i32* %yq seq_cst, align 4")
        lines.append("  fence seq_cst")
        lines.append("  call void @kolt_token_try_claim_resume(i8* %tok, i32 2, i32* %payload.out, i32* %outcome.out)")
        lines.append("  ret void")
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
            lines.append("  ; step32 (retained step-29 probe): inside this coroutine, immediately before the suspend point")
            lines.append("  call void @kolt_clr_coro_probe_before(i8* %tok)")
            lines.append("  %s = call i8 @llvm.coro.suspend(token %save, i1 false)")
            lines.append("  switch i8 %s, label %suspend.exit [")
            lines.append("    i8 0, label %resume.after_suspend")
            lines.append("    i8 1, label %cleanup")
            lines.append("  ]")
            lines.append("resume.after_suspend:")
            lines.append("  ; step32 (retained step-29 probe): inside this coroutine, first action after resume entry")
            lines.append("  call void @kolt_clr_coro_probe_after(i8* %tok)")
            lines.append("  ; step32 cancel branch: query the canceled state BEFORE")
            lines.append("  ; the faulted state and BEFORE any result extraction, so")
            lines.append("  ; a Canceled task (or a Faulted one) never reaches")
            lines.append("  ; kolt_clr_task_result_i32 / Task.Result on this path.")
            isc = fresh2()
            lines.append(f"  {isc} = call i32 @kolt_clr_task_is_canceled(i64 {task_val})")
            iscb = fresh2()
            lines.append(f"  {iscb} = icmp ne i32 {isc}, 0")
            lines.append("  br i1 " + iscb + ", label %resume.after_cancel, label %resume.after_noncancel")
            lines.append("resume.after_noncancel:")
            lines.append("  ; step31 fault branch (retained): query the faulted state")
            lines.append("  ; before any result extraction.")
            isf = fresh2()
            lines.append(f"  {isf} = call i32 @kolt_clr_task_is_faulted(i64 {task_val})")
            isfb = fresh2()
            lines.append(f"  {isfb} = icmp ne i32 {isf}, 0")
            lines.append("  br i1 " + isfb + ", label %resume.after_fault, label %resume.after_success")
            lines.append("resume.after_success:")
            env_r = dict(env)
            valr = fresh2()
            lines.append(f"  {valr} = call i32 @kolt_clr_task_result_i32(i64 {task_val})")
            relr = fresh2()
            lines.append(f"  {relr} = call i32 @kolt_clr_task_release(i64 {task_val})")
            env_r[await_name] = valr
            resr = emit_rest(env_r)
            token_store_i32(fresh2, 16, resr)
            token_store_i32(fresh2, 72, "0")
            token_store_i32(fresh2, 76, "0")
            token_store_i32(fresh2, 80, "0")
            lines.append("  br label %final_suspend")
            lines.append("resume.after_fault:")
            codef = fresh2()
            lines.append(f"  {codef} = call i32 @kolt_clr_task_fault_code(i64 {task_val})")
            relf = fresh2()
            lines.append(f"  {relf} = call i32 @kolt_clr_task_release(i64 {task_val})")
            token_store_i32(fresh2, 72, "2")
            token_store_i32(fresh2, 76, codef)
            token_store_i32(fresh2, 80, "0")
            token_store_i32(fresh2, 16, "-987654321")
            lines.append("  br label %final_suspend")
            lines.append("resume.after_cancel:")
            codex = fresh2()
            lines.append(f"  {codex} = call i32 @kolt_clr_task_cancel_code(i64 {task_val})")
            relx = fresh2()
            lines.append(f"  {relx} = call i32 @kolt_clr_task_release(i64 {task_val})")
            token_store_i32(fresh2, 72, "3")
            token_store_i32(fresh2, 76, codex)
            token_store_i32(fresh2, 80, "1")
            token_store_i32(fresh2, 16, "-987654322")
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
        validate_coro_shapes(funcs, graph, report)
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
