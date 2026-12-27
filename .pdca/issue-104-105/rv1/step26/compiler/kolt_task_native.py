#!/usr/bin/env python3
"""Isolated Step 26 prototype: supported .kolt subset -> LLVM IR (text).

Extends the accepted Step 25 synchronous integer subset (that compiler is
preserved unchanged; this is a separate successor file) with ONE additional
shape: obtaining a CLR Task without awaiting it. Everything outside the
two documented shapes is rejected with ``error: unsupported ...`` on
stderr, exit 1, and no output file.

Shape A (Step 25 integer slice, unchanged semantics):
  fun NAME(p1: Int, ..., pk: Int): Int {     # 1..8 parameters, all Int
      val x = EXPR                           # zero or more val/var locals
      return EXPR                            # exactly one return, last
  }
  EXPR := arithmetic over i32 literals, parameters and earlier locals.

Shape B (Step 26 Task-only obtain):
  import InteropProbe.Reader                 # the only supported import
  fun NAME(): OpaqueTask {
      val task = Reader.ReadAsync()          # zero or more such locals
      return task                            # ... or return Reader.ReadAsync()
  }                                          # ... or: return 0 (null handle)
  ``OpaqueTask`` is the experimental opaque-handle type of this subset; it
  is emitted as LLVM i64. No await, member access on the task, arithmetic
  on the handle, or suspension is part of the subset.

Binding rule for Shape B: a Reader.ReadAsync() call node is emitted only
when a metadata descriptor (produced by the metadata inspector from the
actual InteropProbe.dll) verifies the exact declaration
InteropProbe.Reader.ReadAsync(): System.Threading.Tasks.Task<int>
(public static, 0 parameters, 0 generic parameters; resolved return
TypeRef Task`1 in System.Threading.Tasks with generic argument I4).
The raw signature blob is checked structurally; its coded TypeRef index
byte is assembly-local (Step 24 row 14 = 0x39, this assembly row 15 =
0x3d) and identity is the resolved TypeRef, not the row number. A
missing or mismatching descriptor rejects the source.
The DSL source alone (the name Reader.ReadAsync in text) is never enough.
Emission maps the verified bound declaration to the external native
symbol @kolt_clr_reader_read_async; whether that call exists in the IR at
all is decided purely by the parsed body (a body returning 0 emits no
call), which the same-path sensitivity control in the runner proves.

Usage: kolt_task_native.py <source.kolt> <out.ll> [--metadata <descriptor.json>]
On success writes the IR module (target triple x86_64-pc-linux-gnu,
LLVM 14 textual form) and exits 0. Output is written only after the
whole source has been parsed, checked and (for Shape B calls) bound.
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


class Parser:
    def __init__(self, toks, basename):
        self.toks = toks
        self.i = 0
        self.basename = basename
        self.has_import = False
        self.saw_reader_call = False

    def peek(self):
        return self.toks[self.i]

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
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: 'suspend' functions "
                         "are outside the subset (obtaining a Task must "
                         "not suspend)")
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
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: 'suspend' functions "
                         "are outside the subset")
        if self.peek()[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a single 'fun' "
                f"declaration, found {self.describe(self.peek())!r}")
        self.next()
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: 'suspend' functions "
                         "are outside the subset")
        name = self.expect_ident("function name")
        if name in KEYWORDS:
            raise Reject(f"unsupported function name {name!r}")
        self.expect_punct("(", "starting the parameter list")
        params = []  # list of (name, type)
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
                        f"'Int' parameters are supported")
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
        if rtype == "OpaqueTask":
            result = self.parse_task_body(params)
        else:
            result = self.parse_int_body(params)
        self.skip_semicolons()
        if self.peek()[0] != "eof":
            raise Reject(
                f"unsupported construct after the function: "
                f"{self.describe(self.peek())!r}")
        return (name, result)

    def parse_int_body(self, params):
        if any(t != "Int" for _, t in params):
            raise Reject("unsupported signature: OpaqueTask parameters "
                         "are outside the subset")
        names = [p for p, _ in params]
        if not names:
            raise Reject("unsupported signature: exactly the Int "
                         "parameters of the slice are required "
                         "(zero parameters given)")
        if len(names) > MAX_PARAMS:
            raise Reject(f"unsupported signature: more than "
                         f"{MAX_PARAMS} parameters")
        env = list(names)
        locals_ = []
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
                expr = self.parse_expr(env)
                env.append(lname)
                locals_.append((lname, expr))
                continue
            if tok[1] == "return":
                self.next()
                returned = self.parse_expr(env)
                continue
            raise Reject(
                f"unsupported statement starting with "
                f"{self.describe(tok)!r}: only 'val'/'var' locals and "
                f"a final 'return' are supported")
        return ("int", [p for p, _ in params], locals_, returned)

    def parse_reader_call(self):
        # current token is 'Reader'; consume Reader.ReadAsync()
        self.next()  # Reader
        if not self.is_punct("."):
            raise Reject("unsupported expression: qualified call must "
                         "be Reader.ReadAsync()")
        self.next()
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
            node = self.parse_reader_call()
        elif tok[0] == "ident" and tok[1] not in KEYWORDS:
            self.next()
            if self.is_punct("."):
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{tok[1]!r} (e.g. await) is outside the subset: "
                    f"obtaining a Task must not await it")
            if self.is_punct("("):
                raise Reject(
                    f"unsupported construct: call of {tok[1]!r} is "
                    f"outside the subset")
            if tok[1] not in env:
                raise Reject(f"unsupported name {tok[1]!r}: not an "
                             f"earlier OpaqueTask local")
            node = ("var", tok[1])
        else:
            raise Reject(
                f"unsupported {what} starting with "
                f"{self.describe(tok)!r}: only Reader.ReadAsync(), an "
                f"earlier task local, or 0 are supported")
        if self.peek()[0] == "punct" and self.peek()[1] in "+-*":
            raise Reject("unsupported construct: arithmetic on an "
                         "OpaqueTask handle is outside the subset")
        if self.is_punct("."):
            raise Reject("unsupported construct: member access (e.g. "
                         "await) on an OpaqueTask is outside the subset")
        return node

    def parse_task_body(self, params):
        if params:
            raise Reject("unsupported signature: an OpaqueTask function "
                         "takes no parameters in this subset "
                         "(Reader.ReadAsync() takes none)")
        env = []
        locals_ = []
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
                operand = self.parse_task_operand(env, "task local initializer")
                if operand[0] == "opaque_zero":
                    raise Reject("unsupported task local initializer 0: "
                                 "locals hold Reader.ReadAsync() results")
                env.append(lname)
                locals_.append((lname, operand))
                continue
            if tok[1] == "return":
                self.next()
                returned = self.parse_task_operand(env, "return expression")
                continue
            raise Reject(
                f"unsupported statement starting with "
                f"{self.describe(tok)!r}: only "
                f"'val t = Reader.ReadAsync()' locals and a final "
                f"'return' are supported (no suspend/await)")
        return ("task", locals_, returned)

    # integer expressions (Step 25 subset) --------------------------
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
            if tok[1] in KEYWORDS:
                raise Reject(f"unsupported construct {tok[1]!r} in an "
                             f"expression")
            self.next()
            if self.is_punct("."):
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{tok[1]!r} (e.g. await/Task) is outside the subset")
            if self.is_punct("("):
                raise Reject(
                    f"unsupported construct: call of {tok[1]!r} is "
                    f"outside the subset")
            if self.is_punct("<"):
                raise Reject(
                    f"unsupported construct: generic arguments after "
                    f"{tok[1]!r} are outside the subset")
            if tok[1] not in env:
                raise Reject(f"unsupported name {tok[1]!r}: not a "
                             f"parameter or an earlier local")
            return ("var", tok[1])
        raise Reject(
            f"unsupported expression starting with "
            f"{self.describe(tok)!r}")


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
    # Signature blob structure: 00 (DEFAULT cc) 00 (0 params) 15
    # (GENERICINST) 12 (CLASS) <coded TypeDefOrRef> 01 (1 generic arg)
    # 08 (ELEMENT_TYPE_I4). The coded index byte is assembly-local:
    # its low two bits are the kind (1 = TypeRef) and the remaining
    # bits the TypeRef row, which legitimately differs between the
    # Step 24 assembly (row 14, 0x39) and this assembly (row 15, 0x3d)
    # because the pending fixture references more types. Identity is
    # the RESOLVED TypeRef (checked above), not the raw row number.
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


def emit_header(lines, name, basename):
    lines.append(f"; ModuleID = 'kolt-step26.{name}'")
    lines.append(f"; generated by isolated kolt_task_native.py from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")


def emit_ir(name, result, basename):
    lines = []
    emit_header(lines, name, basename)
    counter = [0]

    def fresh():
        counter[0] += 1
        return f"%v{counter[0]}"

    if result[0] == "int":
        _, params, locals_, returned = result
        sig = ", ".join(f"i32 %{p}" for p in params)
        lines.append(f"define i32 @{name}({sig}) {{")
        lines.append("entry:")
        env = {p: f"%{p}" for p in params}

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
            raise AssertionError(kind)

        for lname, expr in locals_:
            env[lname] = gen(expr)
        value = gen(returned)
        lines.append(f"  ret i32 {value}")
        lines.append("}")
        lines.append("")
        return "\n".join(lines)

    # task form
    _, locals_, returned = result
    has_call = (any(n[0] == "call_reader" for _, n in locals_)
                or returned[0] == "call_reader")
    if has_call:
        lines.append("declare i64 @kolt_clr_reader_read_async()")
        lines.append("")
    lines.append(f"define i64 @{name}() {{")
    lines.append("entry:")
    env = {}

    def gen_task(node):
        if node[0] == "call_reader":
            dest = fresh()
            lines.append(f"  {dest} = call i64 @kolt_clr_reader_read_async()")
            return dest
        if node[0] == "var":
            return env[node[1]]
        if node[0] == "opaque_zero":
            return "0"
        raise AssertionError(node)

    for lname, operand in locals_:
        env[lname] = gen_task(operand)
    value = gen_task(returned)
    lines.append(f"  ret i64 {value}")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def main(argv):
    descriptor = None
    if len(argv) == 3:
        src, out = argv[1], argv[2]
    elif len(argv) == 5 and argv[3] == "--metadata":
        src, out = argv[1], argv[2]
        try:
            with open(argv[4], encoding="utf-8") as fh:
                descriptor = json.load(fh)
        except (OSError, ValueError) as e:
            print(f"error: unsupported metadata descriptor: {e}",
                  file=sys.stderr)
            return 1
    else:
        print("usage: kolt_task_native.py <source.kolt> <out.ll> "
              "[--metadata <descriptor.json>]", file=sys.stderr)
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
        name, result = parser.parse_program()
        if parser.saw_reader_call and not parser.has_import:
            raise Reject(
                "unsupported: Reader.ReadAsync() requires the exact "
                "import InteropProbe.Reader")
        check_metadata(descriptor, parser.saw_reader_call)
        ir = emit_ir(name, result, basename)
    except Reject as e:
        print(f"error: {e} (in {basename})", file=sys.stderr)
        return 1
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
