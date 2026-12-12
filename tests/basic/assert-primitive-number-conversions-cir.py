#!/usr/bin/env python3
"""Statically-primitive number conversions are physical conv nodes, never the Number Any adapter.

A receiver whose static type is the @ClrConv-declaring primitive owner converts in place;
a Number-typed receiver keeps the numberToX(object) adapter dispatch. This is the CIR-level
guard for the primitive-conversion boxing fix: the primitive helpers below must contain a
conv to the callee's own return type and no NumberRuntimeKt.numberTo* call, while the
Number-typed control must still call the adapter.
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
methods = {node["name"]: node for node in objects(cir)
           if "name" in node and "params" in node and "body" in node}


def adapter_calls(method):
    return [node for node in objects(methods[method]["body"])
            if node.get("k") in ("callStatic", "callInstance")
            and str(node.get("method", "")).startswith("numberTo")]


def conversions(method, targets):
    found = []
    for node in objects(methods[method]["body"]):
        if node.get("k") == "conv":
            to = node.get("to") or {}
            if to.get("name") in targets:
                found.append(node)
    return found


# (helper, accepted conv target spellings for its declared return type)
for method, targets in (
        ("numericRepresentationIntToLong", {"long", "System.Int64"}),
        ("numericRepresentationLongToByte", {"sbyte", "System.SByte"}),
        ("numericRepresentationByteToLong", {"long", "System.Int64"}),
        ("numericRepresentationCharCodeToLong", {"long", "System.Int64"})):
    assert method in methods, method
    assert conversions(method, targets), (method, "missing physical conv")
    assert not adapter_calls(method), (method, adapter_calls(method))

assert "numericRepresentationNumberToLong" in methods
control = adapter_calls("numericRepresentationNumberToLong")
assert control and control[0].get("method") == "numberToLong", control
assert not conversions("numericRepresentationNumberToLong", {"long", "System.Int64"}), \
    "Number-typed receiver must keep the adapter dispatch, not conv"
print("primitive number conversions: physical conv for primitive receivers, adapter retained for Number")
