#!/usr/bin/env python3
"""StringBuilder integer append/insert use invariant per-char formatting, never toString mediation.

Guard for the Cluster-C fix in the CLR stdlib actuals (StringBuilderClr.kt): the Int/Long
append and insert routes must emit digits one Char at a time through the BCL
Append(Char)/Insert(int, Char) intrinsics (negative-accumulation, ASCII '-' only), so the
spelling is culture-independent. They must not route through value.toString()
(kotlinValueDescription / toString), must not call the plain BCL Append(int/long) /
Insert(int, int/long) overloads (current-culture spelling), and must not fall back to a
string or CharArray range append. Byte/Short forwarders delegate to these Int routes and
are covered by the existing PortableBuilderTests spelling asserts.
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
    ("append", (SB, "System.Int32"), "Append"),
    ("append", (SB, "System.Int64"), "Append"),
    ("insert", (SB, "System.Int32", "System.Int32"), "Insert"),
    ("insert", (SB, "System.Int32", "System.Int64"), "Insert"),
)
PROHIBITED_PARAMS = {"System.Int32", "System.Int64", "System.String", "System.Char[]"}

for name, params, clr_name in TARGETS:
    key = (name, params)
    assert key in methods, key
    body = methods[key]["body"]

    mediated = [n for n in objects(body) if n.get("method") in ("kotlinValueDescription", "toString")]
    assert not mediated, (key, "toString mediation retained", mediated[:1])

    clr_calls = [n for n in objects(body)
                 if n.get("k") == "clrInstance" and n.get("method") == clr_name]
    assert clr_calls, (key, f"missing BCL {clr_name}(Char) intrinsic call")
    for call in clr_calls:
        member_ref = call.get("memberRef") or {}
        ptypes = [t.get("name") for t in member_ref.get("parameterTypes", [])]
        assert "System.Char" in ptypes, (key, f"{clr_name} call is not the Char overload", ptypes)
        value_params = ptypes[1:] if name == "insert" else ptypes
        assert not (set(value_params) & PROHIBITED_PARAMS), \
            (key, f"{clr_name} call uses a prohibited overload", ptypes)
