#!/usr/bin/env python3
"""Step 54 experimental Kolt lend compiler (isolated prototype only).
Successor of the accepted Step 53 compiler/kolt_lend_outcome.py: the lend
subset, guard checks (guard/lendguard.c byte-identical to Step 46) and guard
deny codes (-11 read / -12 write returned by the kernel) are unchanged;
generated @lend caller bodies emit LINK_ENTER/LINK_ACQUIRE/LINK_REFUSAL/
LINK_KERNEL_ENTER/LINK_KERNEL_RETURN/LINK_GUARD_DENIED/LINK_RELEASE traces
to stderr, and every lend kernel emits a KERNEL_ENTER trace at entry
(kernel_trace.c).

OUTCOME ABI (the Step 53 change, extended in Step 54). Step 53 separated
acquire-denied from the Int payload on the generated managed boundary:
every generated @lend caller returns the Int payload and assigns a
separate `out int outcome` on every path, branching only on the acquire
token before kernel entry; the payload is never compared with any code or
sentinel value. Step 54 extends the same separate-channel principle to
the kernel boundary for refusals AFTER a successful acquire: lend kernels
(sharedRead, mutableAdd, sharedWriteAttempt, readWrongBuf) carry a
synthetic kernel-outcome out-channel (`i32* %kernel_outcome` in IR,
`out int kernelOutcome` at the generated P/Invoke boundary) storing
0=success at entry, 2=read-denied or 3=write-denied in the guard-deny
blocks before returning the kernel-internal -11/-12 code. The generated
@lend caller branches on kernelOutcome (never on the payload result):
kernelOutcome!=0 assigns outcome=kernelOutcome (2 read-denied / 3
write-denied), emits LINK_GUARD_DENIED and returns the dummy payload 0;
kernelOutcome==0 assigns outcome=0 and returns the kernel payload
unchanged, so a successful -11/-12 (computed by the kernel as data) is
delivered with outcome=0 while a guard refusal whose kernel-internal code
is also -11/-12 is delivered with outcome=2/3 -- the numeric coincidence
does not decide the outcome. Acquire-denied remains outcome=1 before any
kernel entry (no token issued, none released). Plain @managed probe
forwarders to lend kernels pass and ignore kernelOutcome, returning the
kernel payload as before (probes are not ordinary lend callers). The
guard check itself (lend_check_read/lend_check_write in the unchanged
guard/lendguard.c) still runs before every buffer access and still
blocks the access on failure; only the reporting of its decision gains
the separate kernel-outcome channel. Discrimination therefore follows
from the representation over the whole Int range, not from the exercised
values; the exercised conflicting values are success -11 (shared sum),
success -12 (mutable element 0), read-denied (-11 internal),
write-denied (-12 internal), acquire-denied and success -21.

Subset (everything else is rejected exit 1 `unsupported`, no outputs):
- `@native fun f(buf: Ptr, len: Int, token: Int, ...): Int` bodies with
  var decls, assignments, `+=`, one-condition `while (i < len) { ... }`
  loops, `return expr` as last top-level statement, Int arithmetic
  (+ - *), native-to-native calls, and the buffer intrinsics
  readU32(buf, idx, token) / writeU32(buf, idx, token, value) plus
  LendGuard.acquireShared/acquireMutable/release calls.
  Every readU32/writeU32 emits a guard check call (lend_check_read /
  lend_check_write) BEFORE the memory access; on failure the generated IR
  branches to a deny block returning -11 (read) / -12 (write) without
  dereferencing the buffer. writeU32 checks write permission before
  evaluating its value argument, so read-modify-write cannot mask a
  write denial as a read denial.
- `@managed fun f(...): Int { return <native>(<own params>...) }`:
  exactly one whole-return native call forwarding own params in order.
- `@lend(shared|mutable)` on a @managed function whose native target has
  exactly one Int `token` param: the generated managed caller acquires a
  shared/mutable token for (buf, len), passes it as the token argument,
  and releases it in a finally block. The Kolt call site omits the token;
  it is supplied by the lend scope. Acquire denial (token 0) sets
  outcome=1, returns the dummy payload 0 (meaningless; ignored by the
  receiver) and performs no access; a guard refusal after successful
  acquire sets outcome=2 (read) or 3 (write) from the kernel-outcome
  channel, emits LINK_GUARD_DENIED and returns the dummy payload 0;
  success sets outcome=0 and returns the kernel payload unchanged (any
  Int value, including -21/-11/-12, is data). Lend targets must be lend
  kernels carrying the kernel-outcome channel; a read-guard scenario may
  pass a second Ptr (the buffer actually read) whose identity the guard
  binds to the acquired token.
Types: Ptr -> LLVM i64 / C# long, Int -> LLVM i32 / C# int. No managed
references cross the ABI in this subset (address + token are values).
Outputs (written only after full validation): <out>/lendbuf.ll,
<out>/generated/LendGenerated.cs, <out>/generated/LendGenerated.csproj,
<out>/lendbuf-capability.json. Exit: 0 ok, 1 unsupported, 2 usage.
"""
import json, os, re, sys

class Unsupported(Exception):
    pass

def fail(kind, msg):
    raise Unsupported(f"unsupported[{kind}]: {msg}")

FUN_RE = re.compile(r"^fun\s+(\w+)\s*\(([^)]*)\)\s*:\s*Int\s*\{\s*$")

def parse_params(text):
    text = text.strip()
    if not text:
        return []
    out = []
    for part in text.split(","):
        m = re.match(r"^\s*(\w+)\s*:\s*(\w+)\s*$", part)
        if not m:
            fail("syntax", f"bad parameter {part!r}")
        if m.group(2) not in ("Int", "Ptr"):
            fail("syntax", f"unknown type {m.group(2)!r} in {part!r}")
        out.append((m.group(1), m.group(2)))
    return out

def parse_sample(text):
    if re.search(r"\b(await|suspend|Task)\b", text):
        fail("await", "await/suspend/Task are outside this synchronous subset")
    if re.search(r"^\s*import\b", text, re.M):
        fail("import", "imports are outside this subset (no adapter calls)")
    lines = []
    for raw in text.splitlines():
        ln = raw.split("//", 1)[0].strip()
        if ln:
            lines.append(ln)
    funcs = []
    pending = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("@"):
            pending.append(ln)
            i += 1
            continue
        m = FUN_RE.match(ln)
        if not m:
            fail("syntax", f"expected function definition, got {ln!r}")
        name, params = m.group(1), parse_params(m.group(2))
        body = []
        depth = 1
        i += 1
        while i < len(lines):
            bl = lines[i]
            i += 1
            if bl == "}":
                depth -= 1
                if depth == 0:
                    break
                body.append(bl)
                continue
            if bl.endswith("{"):
                depth += 1
            body.append(bl)
        else:
            fail("syntax", f"unterminated function {name}")
        regions = [p for p in pending if p in ("@native", "@managed")]
        lends = [p for p in pending if p.startswith("@lend(")]
        unknown = [p for p in pending if p not in regions + lends]
        if unknown:
            fail("annotation", f"{name}: unknown annotation(s) {unknown}")
        if len(regions) != 1:
            fail("unannotated", f"{name}: exactly one of @native/@managed is required, got {regions}")
        if len(lends) > 1:
            fail("annotation", f"{name}: at most one @lend is allowed")
        lend = None
        if lends:
            mm = re.match(r"^@lend\((shared|mutable)\)$", lends[0])
            if not mm:
                fail("annotation", f"{name}: bad lend annotation {lends[0]!r}")
            lend = mm.group(1)
            if regions[0] != "@managed":
                fail("lend-on-native", f"{name}: @lend is only allowed on @managed callers")
        funcs.append({"name": name, "params": params, "region": regions[0][1:],
                      "lend": lend, "body": body})
        pending = []
    if pending:
        fail("syntax", f"dangling annotation(s) {pending}")
    if not funcs:
        fail("syntax", "no functions in sample")
    names = [f["name"] for f in funcs]
    if len(set(names)) != len(names):
        fail("syntax", "duplicate function names")
    return funcs

# ---- expression parsing ----
TOK_RE = re.compile(r"\s*(?:(\d+)|([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)?)|(.))")

def tokenize_expr(s):
    toks, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = TOK_RE.match(s, pos)
        if not m or m.end() == pos:
            fail("syntax", f"bad expression {s!r}")
        pos = m.end()
        if m.group(1) is not None:
            toks.append(("num", m.group(1)))
        elif m.group(2) is not None:
            toks.append(("id", m.group(2)))
        else:
            ch = m.group(3)
            if ch not in "(),+*<>-":
                fail("syntax", f"bad character {ch!r} in expression {s!r}")
            toks.append((ch, ch))
    return toks

class ExprParser:
    def __init__(self, toks):
        self.toks, self.i = toks, 0
    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)
    def next(self):
        t = self.peek(); self.i += 1; return t
    def expect(self, kind):
        t = self.next()
        if t[0] != kind:
            fail("syntax", f"expected {kind!r}, got {t!r}")
        return t
    def at_end(self):
        return self.i >= len(self.toks)
    def parse_expr(self):
        node = self.parse_add()
        return node
    def parse_add(self):
        node = self.parse_term()
        while self.peek()[0] in ("+", "-"):
            op = self.next()[0]
            node = ("bin", op, node, self.parse_term())
        return node
    def parse_term(self):
        node = self.parse_factor()
        while self.peek()[0] == "*":
            self.next()
            node = ("bin", "*", node, self.parse_factor())
        return node
    def parse_factor(self):
        kind, val = self.next()
        if kind == "num":
            return ("num", int(val))
        if kind == "-":
            return ("neg", self.parse_factor())
        if kind == "(":
            node = self.parse_expr()
            self.expect(")")
            return node
        if kind == "id":
            if self.peek()[0] == "(":
                self.next()
                args = []
                if self.peek()[0] != ")":
                    args.append(self.parse_expr())
                    while self.peek()[0] == ",":
                        self.next()
                        args.append(self.parse_expr())
                self.expect(")")
                return ("call", val, args)
            return ("id", val)
        fail("syntax", f"unexpected token {(kind, val)!r} in expression")

def parse_expr(s):
    p = ExprParser(tokenize_expr(s))
    node = p.parse_expr()
    if not p.at_end():
        fail("syntax", f"trailing tokens in expression {s!r}")
    return node

# ---- native statement parsing ----
WHILE_RE = re.compile(r"^while\s*\(\s*(\w+)\s*<\s*(\w+|\d+)\s*\)\s*\{\s*$")
VAR_RE = re.compile(r"^var\s+(\w+)\s*=\s*(.+)$")
RET_RE = re.compile(r"^return\s+(.+)$")
ASSIGN_RE = re.compile(r"^(\w+)\s*(\+=|=)\s*(.+)$")

def parse_block(lines, start, top=False):
    stmts, i = [], start
    while i < len(lines):
        ln = lines[i]
        if ln == "}":
            return stmts, i + 1, True
        m = WHILE_RE.match(ln)
        if m:
            inner, j, closed = parse_block(lines, i + 1)
            if not closed:
                fail("syntax", "unterminated while block")
            stmts.append(("while", m.group(1), m.group(2), inner))
            i = j
            continue
        m = VAR_RE.match(ln)
        if m:
            stmts.append(("var", m.group(1), parse_expr(m.group(2))))
            i += 1; continue
        m = RET_RE.match(ln)
        if m:
            if not top:
                fail("syntax", "return is only allowed as the last top-level statement")
            stmts.append(("return", parse_expr(m.group(1))))
            i += 1; continue
        m = ASSIGN_RE.match(ln)
        if m:
            stmts.append(("assign", m.group(1), m.group(2), parse_expr(m.group(3))))
            i += 1; continue
        if "(" in ln:
            stmts.append(("exprstmt", parse_expr(ln)))
            i += 1; continue
        fail("syntax", f"unrecognized native statement {ln!r}")
    return stmts, i, False

# ---- IR generation ----
# Lend kernels carrying the synthetic kernel-outcome channel (see docstring):
# IR gains a trailing i32* %kernel_outcome param, generated Native_* gains a
# trailing out int kernelOutcome. lend targets must be in this set.
OUTCOME_KERNELS = {"sharedRead", "mutableAdd", "sharedWriteAttempt", "readWrongBuf"}
I32, I64 = "i32", "i64"
def llvm_type(t):
    return I64 if t == "Ptr" else I32

class FnGen:
    def __init__(self, fn, funcs):
        self.fn, self.funcs = fn, funcs
        self.lines, self.counter = [], []
        self.counter = [0]
        self.denies = []  # (label, retcode)
        self.vars = {}    # name -> (slot, type)
    def fresh(self, prefix="t"):
        self.counter[0] += 1
        return f"%{prefix}{self.counter[0]}"
    def emit(self, s):
        self.lines.append("  " + s)
    def load_var(self, name):
        if name not in self.vars:
            fail("unknown-name", f"{self.fn['name']}: unknown variable {name!r}")
        slot, ty = self.vars[name]
        v = self.fresh("v")
        self.emit(f"{v} = load {llvm_type(ty)}, {llvm_type(ty)}* {slot}")
        return v, ty
    def store_var(self, name, value_ssa, ty):
        slot, _ = self.vars[name]
        self.emit(f"store {llvm_type(ty)} {value_ssa}, {llvm_type(ty)}* {slot}")
    def check(self, which, token_ssa, buf_ssa):
        deny_code = -11 if which == "read" else -12
        label = f"deny{len(self.denies)}"
        ok = self.fresh("chk")
        self.emit(f"{ok} = call i32 @lend_check_{which}(i32 {token_ssa}, i64 {buf_ssa})")
        bad = self.fresh("bad")
        self.emit(f"{bad} = icmp eq i32 {ok}, 0")
        self.emit(f"br i1 {bad}, label %{label}, label %cont{len(self.denies)}")
        self.denies.append((label, deny_code))
        self.lines.append(f"cont{len(self.denies) - 1}:")
    def elem_ptr(self, buf_ssa, idx_ssa):
        ext = self.fresh("ext")
        self.emit(f"{ext} = sext i32 {idx_ssa} to i64")
        off = self.fresh("off")
        self.emit(f"{off} = mul i64 {ext}, 4")
        addr = self.fresh("addr")
        self.emit(f"{addr} = add i64 {buf_ssa}, {off}")
        p = self.fresh("p")
        self.emit(f"{p} = inttoptr i64 {addr} to i32*")
        return p
    def gen_expr(self, node):
        kind = node[0]
        if kind == "num":
            return f"{node[1]}", "Int"
        if kind == "neg":
            v, t = self.gen_expr(node[1])
            if t != "Int":
                fail("type", "negation of non-Int")
            r = self.fresh()
            self.emit(f"{r} = sub i32 0, {v}")
            return r, "Int"
        if kind == "id":
            return self.load_var(node[1])
        if kind == "bin":
            _, op, a, b = node
            va, ta = self.gen_expr(a); vb, tb = self.gen_expr(b)
            if ta != "Int" or tb != "Int":
                fail("type", f"arithmetic on non-Int operands in {self.fn['name']}")
            r = self.fresh()
            opn = {"+": "add", "-": "sub", "*": "mul"}[op]
            self.emit(f"{r} = {opn} i32 {va}, {vb}")
            return r, "Int"
        if kind == "call":
            _, name, args = node
            return self.gen_call(name, args)
        fail("syntax", f"bad expression node {node!r}")
    def gen_call(self, name, args):
        if name == "readU32":
            if len(args) != 3:
                fail("arity", "readU32(buf, idx, token)")
            vb, tb = self.gen_expr(args[0]); vi, ti = self.gen_expr(args[1]); vt, tt = self.gen_expr(args[2])
            if tb != "Ptr" or ti != "Int" or tt != "Int":
                fail("type", "readU32 expects (Ptr, Int, Int)")
            self.check("read", vt, vb)
            p = self.elem_ptr(vb, vi)
            v = self.fresh("v")
            self.emit(f"{v} = load i32, i32* {p}")
            return v, "Int"
        if name == "writeU32":
            if len(args) != 4:
                fail("arity", "writeU32(buf, idx, token, value)")
            # Write permission is checked BEFORE evaluating idx/value, so a
            # read-modify-write value cannot mask a write denial with a
            # read denial (stale/shared write tokens report -12).
            vb, tb = self.gen_expr(args[0]); vt, tt = self.gen_expr(args[2])
            if tb != "Ptr" or tt != "Int":
                fail("type", "writeU32 expects (Ptr, Int, Int, Int)")
            self.check("write", vt, vb)
            vi, ti = self.gen_expr(args[1]); vv, tv = self.gen_expr(args[3])
            if ti != "Int" or tv != "Int":
                fail("type", "writeU32 expects (Ptr, Int, Int, Int)")
            p = self.elem_ptr(vb, vi)
            self.emit(f"store i32 {vv}, i32* {p}")
            return "0", "Int"
        guard = {"LendGuard.acquireShared": ("lend_acquire_shared", ["Ptr", "Int"]),
                 "LendGuard.acquireMutable": ("lend_acquire_mutable", ["Ptr", "Int"]),
                 "LendGuard.release": ("lend_release", ["Int"])}
        if name in guard:
            sym, want = guard[name]
            vals = [self.gen_expr(a) for a in args]
            if [t for _, t in vals] != want:
                fail("type", f"{name} expects {want}")
            r = self.fresh()
            rendered = ", ".join(f"{llvm_type(t)} {v}" for v, t in vals)
            self.emit(f"{r} = call i32 @{sym}({rendered})")
            return r, "Int"
        target = self.funcs.get(name)
        if target is None or target["region"] != "native":
            fail("unknown-call", f"{self.fn['name']}: call to non-native/unknown {name!r}")
        if name in OUTCOME_KERNELS:
            fail("kernel-outcome", f"{self.fn['name']}: lend kernel {name!r} carries the kernel-outcome channel and may only be called through the generated managed boundary, not from a native body")
        if name == self.fn["name"]:
            fail("unknown-call", "recursion is outside this subset")
        vals = [self.gen_expr(a) for a in args]
        want = [t for _, t in target["params"]]
        if [t for _, t in vals] != want:
            fail("type", f"call {name} expects {want}")
        r = self.fresh()
        rendered = ", ".join(f"{llvm_type(t)} {v}" for v, t in vals)
        self.emit(f"{r} = call i32 @{name}({rendered})")
        return r, "Int"
    def gen_block(self, stmts):
        for st in stmts:
            if st[0] == "var":
                _, name, expr = st
                if name in self.vars:
                    fail("syntax", f"redeclaration of {name!r}")
                v, ty = self.gen_expr(expr)
                slot = self.fresh("slot")
                self.lines.append(f"  {slot} = alloca {llvm_type(ty)}")
                self.vars[name] = (slot, ty)
                self.store_var(name, v, ty)
            elif st[0] == "assign":
                _, name, op, expr = st
                if name not in self.vars:
                    fail("unknown-name", f"assignment to undeclared {name!r}")
                v, ty = self.gen_expr(expr)
                want_ty = self.vars[name][1]
                if ty != want_ty:
                    fail("type", f"assignment type mismatch for {name!r}")
                if op == "+=":
                    cur, _ = self.load_var(name)
                    r = self.fresh()
                    self.emit(f"{r} = add i32 {cur}, {v}")
                    v = r
                self.store_var(name, v, ty)
            elif st[0] == "exprstmt":
                self.gen_expr(st[1])
            elif st[0] == "while":
                _, lhs, rhs, inner = st
                n = self.counter[0]
                self.lines.append(f"  br label %while{n}.cond")
                self.lines.append(f"while{n}.cond:")
                lv, lt = self.load_var(lhs)
                if re.fullmatch(r"\d+", rhs):
                    rv, rt = rhs, "Int"
                else:
                    rv, rt = self.load_var(rhs)
                if lt != "Int" or rt != "Int":
                    fail("type", "while condition operands must be Int")
                c = self.fresh("cmp")
                self.emit(f"{c} = icmp slt i32 {lv}, {rv}")
                self.lines.append(f"  br i1 {c}, label %while{n}.body, label %while{n}.exit")
                self.lines.append(f"while{n}.body:")
                self.gen_block(inner)
                self.lines.append(f"  br label %while{n}.cond")
                self.lines.append(f"while{n}.exit:")
            elif st[0] == "return":
                v, ty = self.gen_expr(st[1])
                if ty != "Int":
                    fail("type", "return value must be Int in this subset")
                self.emit(f"ret i32 {v}")
            else:
                fail("syntax", f"bad statement {st!r}")
    def generate(self):
        fn = self.fn
        is_outcome_kernel = fn["name"] in OUTCOME_KERNELS
        sig_params = ", ".join(f"{llvm_type(t)} %{n}" for n, t in fn["params"])
        if is_outcome_kernel:
            sig_params = sig_params + ", i32* %kernel_outcome" if sig_params else "i32* %kernel_outcome"
        self.lines.append(f"define i32 @{fn['name']}({sig_params}) {{")
        self.lines.append("entry:")
        if fn["name"] == "mutableAdd":
            if [n for n, _ in fn["params"]] != ["buf", "len", "token", "delta"]:
                fail("kernel-trace", "mutableAdd trace requires params (buf, len, token, delta)")
            self.emit("call void @lend_trace_kernel_mutable(i64 %buf, i32 %token, i32 %delta)")
        if fn["name"] == "sharedRead":
            if [n for n, _ in fn["params"]] != ["buf", "len", "token"]:
                fail("kernel-trace", "sharedRead trace requires params (buf, len, token)")
            self.emit("call void @lend_trace_kernel_shared(i64 %buf, i32 %token)")
        if fn["name"] == "sharedWriteAttempt":
            if [n for n, _ in fn["params"]] != ["buf", "len", "token", "delta"]:
                fail("kernel-trace", "sharedWriteAttempt trace requires params (buf, len, token, delta)")
            self.emit("call void @lend_trace_kernel_shared_write(i64 %buf, i32 %token, i32 %delta)")
        if fn["name"] == "readWrongBuf":
            if [n for n, _ in fn["params"]] != ["buf", "otherBuf", "len", "token"]:
                fail("kernel-trace", "readWrongBuf trace requires params (buf, otherBuf, len, token)")
            self.emit("call void @lend_trace_kernel_read_wrong(i64 %buf, i64 %otherBuf, i32 %token)")
        if is_outcome_kernel:
            self.emit("store i32 0, i32* %kernel_outcome")
        for n, t in fn["params"]:
            slot = self.fresh("slot")
            self.lines.append(f"  {slot} = alloca {llvm_type(t)}")
            self.vars[n] = (slot, t)
            self.store_var(n, f"%{n}", t)
        stmts, _, closed = parse_block(fn["body"], 0, top=True)
        if closed:
            fail("syntax", f"{fn['name']}: stray closing brace")
        if not stmts or stmts[-1][0] != "return":
            fail("syntax", f"{fn['name']}: last top-level statement must be return")
        if any(s[0] == "return" for s in stmts[:-1]):
            fail("syntax", f"{fn['name']}: return only allowed as last statement")
        self.gen_block(stmts)
        for label, code in self.denies:
            self.lines.append(f"{label}:")
            if is_outcome_kernel:
                outcome_code = 2 if code == -11 else 3
                self.lines.append(f"  store i32 {outcome_code}, i32* %kernel_outcome")
            self.lines.append(f"  ret i32 {code}")
        self.lines.append("}")
        self.lines.append("")
        return "\n".join(self.lines)

# ---- managed validation + C# generation ----
def cs_type(t):
    return "long" if t == "Ptr" else "int"

def validate_and_plan_managed(funcs):
    by_name = {f["name"]: f for f in funcs}
    plan = []
    for fn in funcs:
        if fn["region"] != "managed":
            continue
        body = fn["body"]
        if len(body) != 1:
            fail("managed-body", f"{fn['name']}: @managed body must be exactly one return of a native call")
        m = RET_RE.match(body[0])
        if not m:
            fail("managed-body", f"{fn['name']}: @managed body must be a single return statement")
        node = parse_expr(m.group(1))
        if node[0] != "call" or node[1] not in by_name or by_name[node[1]]["region"] != "native":
            fail("managed-body", f"{fn['name']}: @managed return must call a declared @native function")
        target = by_name[node[1]]
        arg_names = []
        for a in node[2]:
            if a[0] != "id":
                fail("managed-body", f"{fn['name']}: @managed call arguments must be own parameters")
            arg_names.append(a[1])
        own = [n for n, _ in fn["params"]]
        if arg_names != own:
            fail("arg-mismatch", f"{fn['name']}: @managed call must forward own params in order, got {arg_names} want {own}")
        entry = {"fn": fn, "target": target}
        if fn["lend"] is None:
            if [(n, t) for n, t in target["params"]] != [(n, t) for n, t in fn["params"]]:
                fail("arg-mismatch", f"{fn['name']}: plain @managed params must exactly match target {target['name']} params")
        else:
            tparams = list(target["params"])
            token_idx = [k for k, (n, t) in enumerate(tparams) if n == "token"]
            if len(token_idx) != 1 or tparams[token_idx[0]][1] != "Int":
                fail("lend-target", f"{fn['name']}: @lend target {target['name']} must have exactly one Int token param")
            rest = tparams[:token_idx[0]] + tparams[token_idx[0] + 1:]
            if rest != list(fn["params"]):
                fail("arg-mismatch", f"{fn['name']}: @lend target params minus token must equal own params")
            if target["name"] not in OUTCOME_KERNELS:
                fail("lend-target", f"{fn['name']}: @lend target {target['name']} must be a lend kernel carrying the kernel-outcome channel")
            ptrs = [n for n, t in fn["params"] if t == "Ptr"]
            if len(ptrs) not in (1, 2):
                fail("lend-target", f"{fn['name']}: @lend caller needs one Ptr param (the acquired buffer) or two (acquired buffer plus the buffer actually accessed)")
            ints = [n for n, t in fn["params"] if t == "Int"]
            if not ints or ints[0] != "len":
                fail("lend-target", f"{fn['name']}: @lend caller first Int param must be named len")
            for need, want in [("acquireShared", [("buf", "Ptr"), ("len", "Int")]),
                               ("acquireMutable", [("buf", "Ptr"), ("len", "Int")]),
                               ("releaseLend", [("token", "Int")])]:
                if need not in by_name or by_name[need]["region"] != "native" or list(by_name[need]["params"]) != want:
                    fail("lend-target", f"@lend requires @native {need} with params {want}")
            entry["token_idx"] = token_idx[0]
            entry["buf_name"] = ptrs[0]
            entry["len_name"] = ints[0]
        plan.append(entry)
    return plan

def gen_csharp(funcs, plan):
    natives = [f for f in funcs if f["region"] == "native"]
    out = []
    out.append("// Generated by kolt_lend_guard.py from lendguard.kolt (experimental prototype, Step 54 successor).")
    out.append("// Lend outcome ABI: return Int is payload (meaningful only on success); out int outcome is 0=success / 1=acquire-denied / 2=read-denied / 3=write-denied, assigned on every path; caller branches on acquire token and on kernelOutcome (separate kernel out-channel: 0 success / 2 read-denied / 3 write-denied), never on payload.")
    out.append("// Ordinary P/Invoke only: DllImport(Cdecl) + CallConvCdecl on every extern.")
    out.append("using System;")
    out.append("using System.Runtime.CompilerServices;")
    out.append("using System.Runtime.InteropServices;")
    out.append("")
    out.append("namespace LendGen")
    out.append("{")
    out.append("    public static class LendGenerated")
    out.append("    {")
    for fn in natives:
        sig = ", ".join(f"{cs_type(t)} {n}" for n, t in fn["params"])
        if fn["name"] in OUTCOME_KERNELS:
            sig = sig + ", out int kernelOutcome" if sig else "out int kernelOutcome"
        out.append(f"        [DllImport(\"liblendbuf.so\", EntryPoint = \"{fn['name']}\", CallingConvention = CallingConvention.Cdecl)]")
        out.append("        [UnmanagedCallConv(CallConvs = new Type[] { typeof(CallConvCdecl) })]")
        out.append(f"        private static extern int Native_{fn['name']}({sig});")
        out.append("")
    for e in plan:
        fn, target = e["fn"], e["target"]
        sig = ", ".join(f"{cs_type(t)} {n}" for n, t in fn["params"])
        call_args = [n for n, _ in target["params"]]
        if fn["lend"] is None:
            out.append(f"        public static int {fn['name']}({sig})")
            out.append("        {")
            if target["name"] in OUTCOME_KERNELS:
                rendered = ", ".join(call_args)
                rendered = rendered + ", out int ignoredKernelOutcome" if rendered else "out int ignoredKernelOutcome"
                out.append(f"            int result = Native_{target['name']}({rendered}); // probe forwarder: kernelOutcome channel ignored, payload returned as before")
                out.append("            return result;")
            else:
                rendered = ", ".join(call_args)
                out.append(f"            return Native_{target['name']}({rendered});")
            out.append("        }")
        else:
            acquire = "Native_acquireShared" if fn["lend"] == "shared" else "Native_acquireMutable"
            rendered_args = []
            for n, _ in target["params"]:
                rendered_args.append("token" if n == "token" else n)
            rendered = ", ".join(rendered_args)
            buf_name, len_name = e["buf_name"], e["len_name"]
            extra = [(n, t) for n, t in fn["params"] if n not in (buf_name, len_name)]
            extra_s = "".join(f" {n}={{{n}}}" for n, _ in extra)
            out.append(f"        // @lend({fn['lend']}) scope: acquire before access, release in finally (traced).")
            assert sig, "lend caller needs params for outcome channel"
            out.append(f"        public static int {fn['name']}({sig}, out int outcome)")
            out.append("        {")
            out.append(f'            Console.Error.WriteLine($"LINK_ENTER caller={fn["name"]} buf=0x{{{buf_name}:X}} len={{{len_name}}}{extra_s}");')
            out.append(f"            int token = {acquire}({buf_name}, {len_name});")
            out.append(f'            Console.Error.WriteLine($"LINK_ACQUIRE caller={fn["name"]} buf=0x{{{buf_name}:X}} token={{token}}");')
            out.append("            if (token == 0)")
            out.append("            {")
            out.append("                outcome = 1;")
            out.append(f'                Console.Error.WriteLine($"LINK_REFUSAL caller={fn["name"]} buf=0x{{{buf_name}:X}} token=0 outcome=1 payload=0 kernelLaunched=false tokenReleased=false");')
            out.append("                return 0; // dummy payload only: outcome channel carries acquire-denied; no access performed, unissued token not released")
            out.append("            }")
            out.append("            try")
            out.append("            {")
            out.append(f'                Console.Error.WriteLine($"LINK_KERNEL_ENTER caller={fn["name"]} target={target["name"]} buf=0x{{{buf_name}:X}} token={{token}}{extra_s}");')
            rendered_ko = rendered + ", out int kernelOutcome" if rendered else "out int kernelOutcome"
            out.append(f"                int result = Native_{target['name']}({rendered_ko});")
            out.append(f'                Console.Error.WriteLine($"LINK_KERNEL_RETURN caller={fn["name"]} target={target["name"]} buf=0x{{{buf_name}:X}} token={{token}} result={{result}} kernelOutcome={{kernelOutcome}}");')
            out.append("                if (kernelOutcome != 0)")
            out.append("                {")
            out.append("                    outcome = kernelOutcome;")
            out.append(f'                    Console.Error.WriteLine($"LINK_GUARD_DENIED caller={fn["name"]} target={target["name"]} buf=0x{{{buf_name}:X}} token={{token}} result={{result}} kernelOutcome={{kernelOutcome}} outcome={{outcome}} payload=0");')
            out.append("                    return 0; // dummy payload only: kernel-outcome channel carries the guard refusal (2 read / 3 write); denied access was not performed by the kernel")
            out.append("                }")
            out.append("                outcome = 0;")
            out.append("                return result;")
            out.append("            }")
            out.append("            finally")
            out.append("            {")
            out.append("                int released = Native_releaseLend(token);")
            out.append(f'                Console.Error.WriteLine($"LINK_RELEASE caller={fn["name"]} buf=0x{{{buf_name}:X}} token={{token}} released={{released}}");')
            out.append("            }")
            out.append("        }")
        out.append("")
    out.append("    }")
    out.append("}")
    out.append("")
    return "\n".join(out)

GENERATED_CSPROJ = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>disable</ImplicitUsings>
    <Nullable>disable</Nullable>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>
    <AssemblyName>LendGenerated</AssemblyName>
    <RootNamespace>LendGen</RootNamespace>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="LendGenerated.cs" />
  </ItemGroup>
</Project>
"""

def main(argv):
    if len(argv) != 3:
        print("usage: kolt_lend_guard.py <sample.kolt> <outdir>", file=sys.stderr)
        return 2
    sample_path, outdir = argv[1], argv[2]
    try:
        text = open(sample_path, encoding="utf-8").read()
        funcs = parse_sample(text)
        by_name = {f["name"]: f for f in funcs}
        plan = validate_and_plan_managed(funcs)
        # Reject buffer intrinsics in managed bodies (only single return of
        # a native call is allowed there; already enforced structurally).
        ir_parts = ["; Generated by kolt_lend_guard.py (experimental prototype).",
                    "; target x86_64-pc-linux-gnu via llc in runner.",
                    "target triple = \"x86_64-pc-linux-gnu\"",
                    ""]
        for decl in ["declare i32 @lend_acquire_shared(i64, i32)",
                     "declare i32 @lend_acquire_mutable(i64, i32)",
                     "declare i32 @lend_release(i32)",
                     "declare i32 @lend_check_read(i32, i64)",
                     "declare i32 @lend_check_write(i32, i64)",
                     "declare void @lend_trace_kernel_mutable(i64, i32, i32)",
                     "declare void @lend_trace_kernel_shared(i64, i32)",
                     "declare void @lend_trace_kernel_shared_write(i64, i32, i32)",
                     "declare void @lend_trace_kernel_read_wrong(i64, i64, i32)"]:
            ir_parts.append(decl)
        ir_parts.append("")
        for fn in funcs:
            if fn["region"] == "native":
                ir_parts.append(FnGen(fn, by_name).generate())
        ir_text = "\n".join(ir_parts)
        cs_text = gen_csharp(funcs, plan)
        capability = {
            "sample": os.path.basename(sample_path),
            "functions": [
                {"name": f["name"], "region": f["region"], "lend": f["lend"],
                 "params": [{"name": n, "type": t} for n, t in f["params"]]}
                for f in funcs],
            "managed": [
                {"name": e["fn"]["name"], "lend": e["fn"]["lend"], "target": e["target"]["name"],
                 "token_idx": e.get("token_idx")}
                for e in plan],
            "guard_call_sites": {sym: ir_text.count("call i32 @" + sym + "(") for sym in
                                 ["lend_acquire_shared", "lend_acquire_mutable", "lend_release",
                                  "lend_check_read", "lend_check_write"]},
            "kernel_trace_call_sites": {"lend_trace_kernel_mutable": ir_text.count("call void @lend_trace_kernel_mutable("),
                                        "lend_trace_kernel_shared": ir_text.count("call void @lend_trace_kernel_shared("),
                                        "lend_trace_kernel_shared_write": ir_text.count("call void @lend_trace_kernel_shared_write("),
                                        "lend_trace_kernel_read_wrong": ir_text.count("call void @lend_trace_kernel_read_wrong(")},
            "deny_return_codes": {"read": -11, "write": -12},
            "lend_outcome_codes": {"success": 0, "acquire_denied": 1, "read_denied": 2, "write_denied": 3},
            "kernel_outcome_codes": {"success": 0, "read_denied": 2, "write_denied": 3},
            "lend_outcome_contract": "generated @lend callers return payload Int and assign out outcome (0 success / 1 acquire-denied / 2 read-denied / 3 write-denied) on every path; acquire branch basis token only before kernel entry, guard branch basis kernelOutcome only after kernel return, payload never compared; dummy payload 0 on any refusal is meaningless; no successful Int value excluded (successful -11/-12 delivered with outcome=0, kernel-internal -11/-12 on guard denial delivered with outcome=2/3 via the separate kernel-outcome channel)",
        }
    except Unsupported as e:
        print(str(e), file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"unsupported[io]: {e}", file=sys.stderr)
        return 1
    # Validation complete: write outputs only now.
    gen_dir = os.path.join(outdir, "generated")
    os.makedirs(gen_dir, exist_ok=True)
    with open(os.path.join(outdir, "lendbuf.ll"), "w", encoding="utf-8") as fh:
        fh.write(ir_text)
    with open(os.path.join(gen_dir, "LendGenerated.cs"), "w", encoding="utf-8") as fh:
        fh.write(cs_text)
    with open(os.path.join(gen_dir, "LendGenerated.csproj"), "w", encoding="utf-8") as fh:
        fh.write(GENERATED_CSPROJ)
    with open(os.path.join(outdir, "lendbuf-capability.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(capability, indent=2) + "\n")
    print("OK generated lendbuf.ll + generated/LendGenerated.cs")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
