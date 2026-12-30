#!/usr/bin/env python3
"""StringBuilder Int/Long append routes allocate no per-call heap CharArray scratch.

Guard for the Step-5 heap-scratch elimination in the CLR stdlib actuals
(StringBuilderClr.kt): append(Int) and append(Long) must keep the invariant
per-digit Append(Char) spelling of the Step-4 guard (no toString mediation, no
plain BCL Append(int/long) current-culture overload, no string/CharArray range
append) and must format digits into scoped stack scratch (stackAlloc of Char)
instead of allocating a fresh heap CharArray(20) on every call. The insert
routes are deliberately NOT asserted scratch-free here: insert(Int/Long) keeps
its Step-4 heap CharArray scratch (deferred, outside the Step-5 credited
scope) and is covered by assert-stringbuilder-int-append-cir.py.
"""
import json
import sys


def objects(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from objects(child)


with open(sys.argv[1], encoding="utf-8") as stream:
    cir = json.load(stream)
methods = {}
for node in objects(cir):
    if "name" in node and "params" in node and "body" in node:
        params = tuple(p.get("type", {}).get("name") for p in node["params"])
        methods[(node["name"], params)] = node

SB = "System.Text.StringBuilder"
TARGETS = (
    ("append", (SB, "System.Int32")),
    ("append", (SB, "System.Int64")),
)
PROHIBITED_PARAMS = {"System.Int32", "System.Int64", "System.String", "System.Char[]"}

for name, params in TARGETS:
    key = (name, params)
    assert key in methods, key
    body = methods[key]["body"]

    mediated = [n for n in objects(body) if n.get("method") in ("kotlinValueDescription", "toString")]
    assert not mediated, (key, "toString mediation retained", mediated[:1])

    clr_calls = [n for n in objects(body)
                 if n.get("k") == "clrInstance" and n.get("method") == "Append"]
    assert clr_calls, (key, "missing BCL Append(Char) intrinsic call")
    for call in clr_calls:
        member_ref = call.get("memberRef") or {}
        ptypes = [t.get("name") for t in member_ref.get("parameterTypes", [])]
        assert "System.Char" in ptypes, (key, "Append call is not the Char overload", ptypes)
        assert not (set(ptypes) & PROHIBITED_PARAMS), \
            (key, "Append call uses a prohibited overload", ptypes)

    heap_scratch = [n for n in objects(body)
                    if n.get("k") == "newArraySized"
                    and (n.get("elem") or {}).get("name") == "System.Char"]
    assert not heap_scratch, (key, "per-call heap CharArray scratch retained", heap_scratch[:1])

    stack_scratch = [n for n in objects(body)
                     if n.get("k") == "stackAlloc"
                     and (n.get("elem") or {}).get("name") == "System.Char"]
    assert stack_scratch, (key, "missing stack Char scratch (stackAlloc)")

print("stringbuilder append scratch-free: stack Char scratch, no heap CharArray, no toString mediation")
