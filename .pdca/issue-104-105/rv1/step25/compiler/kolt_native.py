#!/usr/bin/env python3
"""Isolated Step 25 prototype: supported .kolt subset -> LLVM IR (text).

Supported subset (explicit, everything else is rejected with
``error: unsupported ...`` on stderr and exit 1, producing no output file):

  fun NAME(p1: Int, ..., pk: Int): Int {     # 1..8 parameters, all Int
      val x1 = EXPR                          # zero or more val/var locals
      return EXPR                            # exactly one return, last
  }
  EXPR := term (('+'|'-') term)*
  term := factor ('*' factor)*
  factor := INTLIT | IDENT | '(' EXPR ')' | '-' factor | '+' factor

Identifiers in expressions must be parameters or earlier locals.
Int literals are decimal, 0..2147483647.  Arithmetic is i32 wrapping
(LLVM add/sub/mul on i32 without nsw/nuw).  Suspend/Task/await/member
access/calls/generics/other types/imports/control flow/strings are
outside the subset and are rejected, never silently stubbed.

Usage: kolt_native.py <source.kolt> <out.ll>
On success writes the IR module (target triple x86_64-pc-linux-gnu,
LLVM 14 textual form) and exits 0.  The output is written only after
the whole source has been parsed and checked.
"""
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
    pos = 0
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

    def peek(self):
        return self.toks[self.i]

    def next(self):
        tok = self.toks[self.i]
        self.i += 1
        return tok

    def describe(self, tok):
        return tok[1] if tok[1] else "end of file"

    def expect_punct(self, ch, what):
        tok = self.peek()
        if tok[0] != "punct" or tok[1] != ch:
            raise Reject(
                f"unsupported syntax: expected {ch!r} {what}, "
                f"found {self.describe(tok)!r}")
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
        while self.peek()[0] == "punct" and self.peek()[1] == ";":
            self.next()

    # grammar -------------------------------------------------------
    def parse_program(self):
        self.skip_semicolons()
        tok = self.peek()
        if tok[1] == "suspend":
            raise Reject("unsupported construct: 'suspend' functions "
                         "are outside the synchronous subset")
        if tok[1] == "import":
            raise Reject("unsupported construct: 'import' declarations "
                         "are outside the subset")
        if tok[1] != "fun":
            raise Reject(
                f"unsupported construct: expected a single 'fun' "
                f"declaration, found {self.describe(tok)!r}")
        self.next()
        if self.peek()[1] == "suspend":
            raise Reject("unsupported construct: 'suspend' functions "
                         "are outside the synchronous subset")
        name = self.expect_ident("function name")
        if name in KEYWORDS:
            raise Reject(f"unsupported function name {name!r}")
        self.expect_punct("(", "starting the parameter list")
        params = []
        if not (self.peek()[0] == "punct" and self.peek()[1] == ")"):
            while True:
                pname = self.expect_ident("parameter name")
                if pname in KEYWORDS:
                    raise Reject(f"unsupported parameter name {pname!r}")
                if pname in params:
                    raise Reject(f"duplicate parameter name {pname!r}")
                self.expect_punct(":", "before a parameter type")
                ptype = self.expect_ident("parameter type")
                if ptype != "Int":
                    raise Reject(
                        f"unsupported parameter type {ptype!r}: "
                        f"only 'Int' parameters are supported")
                params.append(pname)
                if self.peek()[1] == ",":
                    self.next()
                    continue
                break
        self.expect_punct(")", "ending the parameter list")
        if not params:
            raise Reject("unsupported signature: exactly the Int "
                         "parameters of the slice are required "
                         "(zero parameters given)")
        if len(params) > MAX_PARAMS:
            raise Reject(f"unsupported signature: more than "
                         f"{MAX_PARAMS} parameters")
        self.expect_punct(":", "before the return type")
        rtype = self.expect_ident("return type")
        if rtype != "Int":
            raise Reject(f"unsupported return type {rtype!r}: "
                         f"only 'Int' result is supported")
        self.expect_punct("{", "starting the function body")
        env = list(params)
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
                raise Reject("unsupported body: statements after "
                             "'return'")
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
        self.skip_semicolons()
        if self.peek()[0] != "eof":
            raise Reject(
                f"unsupported construct after the function: "
                f"{self.describe(self.peek())!r}")
        return name, params, locals_, returned

    def parse_expr(self, env):
        node = self.parse_term(env)
        while self.peek()[0] == "punct" and self.peek()[1] in "+-":
            op = self.next()[1]
            rhs = self.parse_term(env)
            node = ("bin", op, node, rhs)
        return node

    def parse_term(self, env):
        node = self.parse_factor(env)
        while self.peek()[0] == "punct" and self.peek()[1] == "*":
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
            nxt = self.peek()
            if nxt[0] == "punct" and nxt[1] == ".":
                raise Reject(
                    f"unsupported construct: member access after "
                    f"{tok[1]!r} (e.g. await/Task) is outside the subset")
            if nxt[0] == "punct" and nxt[1] == "(":
                raise Reject(
                    f"unsupported construct: call of {tok[1]!r} is "
                    f"outside the subset")
            if nxt[0] == "punct" and nxt[1] == "<":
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


def emit_ir(name, params, locals_, returned, basename):
    lines = []
    lines.append(f"; ModuleID = 'kolt-step25.{name}'")
    lines.append(f"; generated by isolated kolt_native.py from {basename}")
    lines.append(f"source_filename = \"{basename}\"")
    lines.append('target datalayout = '
                 '"e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"')
    lines.append('target triple = "x86_64-pc-linux-gnu"')
    lines.append("")
    sig = ", ".join(f"i32 %{p}" for p in params)
    lines.append(f"define i32 @{name}({sig}) {{")
    lines.append("entry:")
    env = {p: f"%{p}" for p in params}
    counter = [0]

    def fresh():
        counter[0] += 1
        return f"%v{counter[0]}"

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
    result = gen(returned)
    lines.append(f"  ret i32 {result}")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def main(argv):
    if len(argv) != 3:
        print("usage: kolt_native.py <source.kolt> <out.ll>",
              file=sys.stderr)
        return 2
    src, out = argv[1], argv[2]
    basename = os.path.basename(src)
    try:
        with open(src, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        print(f"error: cannot read source: {e}", file=sys.stderr)
        return 1
    try:
        toks = tokenize(text, basename)
        name, params, locals_, returned = Parser(toks, basename).parse_program()
        ir = emit_ir(name, params, locals_, returned, basename)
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
