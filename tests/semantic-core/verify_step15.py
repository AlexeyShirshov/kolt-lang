#!/usr/bin/env python3
"""Structural assertions for the step-15 semantic-core cases (issue-61).

Modes:
  positive <fixture> <output>
      Bound model: no diagnostics, every REF resolves to a collected PARAM/LOCAL
      declaration identity, plus per-fixture shape checks (nested definite
      assignment, literal while(true) flow facts, source overload selection).
  bir-<case> <bir.json>
      BIR shape checks (uninitialized vars, while nodes, overload methods/calls
      bound by exact declarationId + signature).
"""
import json
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')


def fields(line):
    result = {}
    for match in FIELD_RE.finditer(line):
        result[match.group(1)] = match.group(3) if match.group(3) is not None else match.group(4)
    return result


def parse_output(text):
    parsed = {
        "result": None,
        "diagnostics": [],
        "functions": [],
        "params": [],
        "locals": [],
        "refs": [],
        "assigns": [],
        "kotlin_calls": [],
    }
    for raw in text.splitlines():
        if raw.startswith("RESULT "):
            parsed["result"] = fields(raw)
        elif raw.startswith("DIAGNOSTIC "):
            parsed["diagnostics"].append(fields(raw))
        elif raw.startswith("FUNCTION "):
            parsed["functions"].append(fields(raw))
        elif raw.startswith("PARAM "):
            parsed["params"].append(fields(raw))
        elif raw.startswith("LOCAL "):
            parsed["locals"].append(fields(raw))
        elif raw.startswith("REF "):
            parsed["refs"].append(fields(raw))
        elif raw.startswith("ASSIGN "):
            parsed["assigns"].append(fields(raw))
        elif raw.startswith("KOTLIN_CALL "):
            parsed["kotlin_calls"].append(fields(raw))
    return parsed


def check_positive(fixture_path, output_path):
    parsed = parse_output(output_path.read_text())
    assert parsed["result"] == {"bound": "true", "diagnostics": "0"}, parsed["result"]
    assert parsed["diagnostics"] == [], "positive output carries diagnostics"
    known_decls = {p["decl"] for p in parsed["params"]} | {loc["decl"] for loc in parsed["locals"]}
    for ref in parsed["refs"]:
        assert ref["decl"] in known_decls, f"REF {ref.get('name')} decl {ref.get('decl')} is not a known declaration"
    name = fixture_path.name
    locals_by_name = {}
    for loc in parsed["locals"]:
        locals_by_name.setdefault(loc["name"], []).append(loc)
    functions_by_name = {}
    for fn in parsed["functions"]:
        functions_by_name.setdefault(fn["name"], []).append(fn)
    if name == "nested-branches.kolt":
        values = locals_by_name.get("value", [])
        assert len(values) == 2, values
        assert all(v["initType"] == "-" for v in values), values
        decls = {v["decl"] for v in values}
        assert len(decls) == 2, decls
        assign_counts = sorted(
            sum(1 for a in parsed["assigns"] if a.get("targetDecl") == d) for d in decls
        )
        assert assign_counts == [1, 4], assign_counts
    elif name == "while-true.kolt":
        for fn_name in ("firstHit", "countdownFrom"):
            fns = functions_by_name.get(fn_name, [])
            assert len(fns) == 1, (fn_name, fns)
            assert fns[0].get("flowCanCompleteNormally") == "false", fns[0]
    elif name == "overloads.kolt":
        picks = functions_by_name.get("pick", [])
        assert len(picks) == 2, picks
        by_signature = {p["signature"]: p["decl"] for p in picks}
        assert set(by_signature) == {"pick(value: Int): Int", "pick(flag: Boolean): Int"}, by_signature
        assert len(set(by_signature.values())) == 2, by_signature
        calls = [c for c in parsed["kotlin_calls"] if c.get("callee") == "pick"]
        assert len(calls) == 2, calls
        selected = {(c["signature"], c["argTypes"]) for c in calls}
        assert selected == {
            ("pick(value: Int): Int", "Int"),
            ("pick(flag: Boolean): Int", "Boolean"),
        }, selected
        for call in calls:
            assert call["decl"] == by_signature[call["signature"]], call
    print(f"OK positive fixture={fixture_path} functions={len(parsed['functions'])} locals={len(parsed['locals'])} refs={len(parsed['refs'])} kotlin_calls={len(parsed['kotlin_calls'])}")


def walk_nodes(node, out):
    if isinstance(node, dict):
        out.append(node)
        for value in node.values():
            walk_nodes(value, out)
    elif isinstance(node, list):
        for item in node:
            walk_nodes(item, out)


def check_bir(case, bir_path):
    document = json.loads(bir_path.read_text())
    nodes = []
    walk_nodes(document, nodes)
    methods = document.get("methods", [])
    assert methods, "BIR carries no methods"
    if case == "bir-nested":
        by_name = {m.get("name"): m for m in methods}
        assert {"nestedValue", "returningBranch"} <= set(by_name), by_name.keys()
        vars_ = [n for n in nodes if n.get("k") == "var" and n.get("name") == "value"]
        assert len(vars_) == 2 and all("init" not in v for v in vars_), vars_
    elif case == "bir-while-true":
        by_name = {m.get("name"): m for m in methods}
        assert {"firstHit", "countdownFrom"} <= set(by_name), by_name.keys()
        whiles = [n for n in nodes if n.get("k") == "while"]
        assert len(whiles) == 2, whiles
        for node in whiles:
            cond = node.get("cond", {})
            assert cond.get("value") is True, cond
        for fn_name in ("firstHit", "countdownFrom"):
            body = by_name[fn_name].get("body", [])
            assert body and body[-1].get("k") == "while", (fn_name, body)
    elif case == "bir-overloads":
        picks = [m for m in methods if m.get("name") == "pick"]
        assert len(picks) == 2, picks
        by_decl = {}
        for method in picks:
            param_types = tuple(p.get("type", {}).get("name") for p in method.get("params", []))
            assert len(param_types) == 1, param_types
            by_decl[method.get("declarationId")] = param_types[0]
        assert set(by_decl.values()) == {"kotlin.Int", "kotlin.Boolean"}, by_decl
        calls = [n for n in nodes if n.get("k") == "callStatic" and n.get("method") == "pick"]
        assert len(calls) == 2, calls
        for call in calls:
            sig_types = tuple(t.get("name") for t in call.get("sig", []))
            assert len(sig_types) == 1, sig_types
            decl = call.get("declarationId")
            assert decl in by_decl, call
            assert by_decl[decl] == sig_types[0], (call, by_decl)
    else:
        raise AssertionError(f"unknown bir case {case}")
    print(f"OK bir case={case} file={bir_path} methods={len(methods)}")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "positive":
        check_positive(Path(sys.argv[2]), Path(sys.argv[3]))
        return
    if len(sys.argv) == 3 and sys.argv[1].startswith("bir-"):
        check_bir(sys.argv[1], Path(sys.argv[2]))
        return
    print("usage: verify_step15.py positive <fixture> <output> | bir-<case> <bir.json>", file=sys.stderr)
    raise SystemExit(2)


if __name__ == "__main__":
    main()
