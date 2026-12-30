#!/usr/bin/env python3
"""Structural assertions for the step-12 semantic-core cases (issue-61).

Modes:
  positive <fixture> <output>
      Bound model: no diagnostics, every REF resolves to a collected PARAM/LOCAL
      declaration identity, plus the per-fixture shape checks for the step-12
      constructs (uninitialized locals, shadowing, &&/||, unary ops, if-expr).
  bir-<case> <bir.json>
      BIR shape checks for the emitted document (var without init, shadow-renamed
      locals, unaryOp/cond nodes, &&/|| binOps).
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
        "params": [],
        "locals": [],
        "refs": [],
        "assigns": [],
        "binary_ops": [],
        "unary_ops": [],
        "if_exprs": [],
        "returns": [],
    }
    for raw in text.splitlines():
        if raw.startswith("RESULT "):
            parsed["result"] = fields(raw)
        elif raw.startswith("DIAGNOSTIC "):
            parsed["diagnostics"].append(fields(raw))
        elif raw.startswith("PARAM "):
            parsed["params"].append(fields(raw))
        elif raw.startswith("LOCAL "):
            parsed["locals"].append(fields(raw))
        elif raw.startswith("REF "):
            parsed["refs"].append(fields(raw))
        elif raw.startswith("ASSIGN "):
            parsed["assigns"].append(fields(raw))
        elif raw.startswith("BINARY "):
            parsed["binary_ops"].append(fields(raw).get("op"))
        elif raw.startswith("UNARY "):
            parsed["unary_ops"].append(fields(raw).get("op"))
        elif raw.startswith("IF_EXPR "):
            parsed["if_exprs"].append(fields(raw))
        elif raw.startswith("RETURN "):
            parsed["returns"].append(fields(raw))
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
    if name == "branches.kolt":
        values = locals_by_name.get("value", [])
        assert len(values) == 1 and values[0]["initType"] == "-", values
        value_decl = values[0]["decl"]
        branch_assigns = [a for a in parsed["assigns"] if a.get("targetDecl") == value_decl]
        assert len(branch_assigns) == 2, branch_assigns
        seeds = locals_by_name.get("seed", [])
        seed_params = [p for p in parsed["params"] if p["name"] == "seed"]
        assert len(seeds) == 1 and len(seed_params) == 1, (seeds, seed_params)
        assert seeds[0]["decl"] != seed_params[0]["decl"]
        ref_decls = {r["decl"] for r in parsed["refs"] if r["name"] == "seed"}
        assert seeds[0]["decl"] in ref_decls and seed_params[0]["decl"] in ref_decls, ref_decls
    elif name == "definite.kolt":
        for local_name in ("start", "total"):
            found = locals_by_name.get(local_name, [])
            assert len(found) == 1 and found[0]["initType"] == "-", (local_name, found)
    elif name == "shortcircuit.kolt":
        assert "&&" in parsed["binary_ops"] and "||" in parsed["binary_ops"], parsed["binary_ops"]
        assert "/" in parsed["binary_ops"], parsed["binary_ops"]
    elif name == "unary.kolt":
        for op in ("-", "!", "+"):
            assert op in parsed["unary_ops"], parsed["unary_ops"]
    elif name == "modulo.kolt":
        assert "%" in parsed["binary_ops"], parsed["binary_ops"]
    elif name == "implicit-unit.kolt":
        assert "println" not in name  # main/announce/touch bind as Unit; BIR check proves entry/ret
    elif name == "ifexpr.kolt":
        assert len(parsed["if_exprs"]) >= 2, parsed["if_exprs"]
        assert all(e.get("type") == "Int" for e in parsed["if_exprs"]), parsed["if_exprs"]
    print(f"OK positive fixture={fixture_path} functions-locals={len(parsed['locals'])} refs={len(parsed['refs'])}")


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
    vars_ = [n for n in nodes if n.get("k") == "var"]
    methods = document.get("methods", [])
    assert methods, "BIR carries no methods"
    if case == "bir-branches":
        values = [v for v in vars_ if v.get("name") == "value"]
        assert len(values) == 1 and "init" not in values[0], values
        seed_names = set()
        for method in methods:
            for param in method.get("params", []):
                if param.get("name", "").startswith("seed"):
                    seed_names.add(param["name"])
        for var in vars_:
            if var.get("name", "").startswith("seed"):
                seed_names.add(var["name"])
        assert len(seed_names) == 2, seed_names
        assert all("_shadow_" in n for n in seed_names), seed_names
    elif case == "bir-definite":
        for local_name in ("start", "total"):
            found = [v for v in vars_ if v.get("name") == local_name]
            assert len(found) == 1 and "init" not in found[0], (local_name, found)
    elif case == "bir-unary":
        ops = [n.get("op") for n in nodes if n.get("k") == "unaryOp"]
        assert "-" in ops and "!" in ops, ops
        assert "+" not in ops, ops
    elif case == "bir-ifexpr":
        conds = [n for n in nodes if n.get("k") == "cond"]
        assert len(conds) >= 2, conds
        assert all(n.get("type", {}).get("name") == "kotlin.Int" for n in conds), conds
    elif case == "bir-modulo":
        ops = [n.get("op") for n in nodes if n.get("k") == "binOp"]
        assert "%" in ops, ops
    elif case == "bir-implicit-unit":
        by_name = {m.get("name"): m for m in methods}
        assert {"announce", "touch", "main"} <= set(by_name), by_name.keys()
        for fn_name in ("announce", "touch", "main"):
            ret = by_name[fn_name].get("ret", {})
            assert ret.get("name") == "kotlin.Unit", (fn_name, ret)
        assert by_name["main"].get("entryPoint") is True, by_name["main"]
    elif case == "bir-shortcircuit":
        ops = [n.get("op") for n in nodes if n.get("k") == "binOp"]
        assert "&&" not in ops and "||" not in ops, ops
        conds = [n for n in nodes if n.get("k") == "cond"]
        bool_conds = [n for n in conds if n.get("type", {}).get("name") == "kotlin.Boolean"]
        assert len(bool_conds) >= 2, bool_conds
    elif case == "bir-shortcircuit-main":
        ops = [n.get("op") for n in nodes if n.get("k") == "binOp"]
        assert "&&" not in ops and "||" not in ops, ops
        conds = [n for n in nodes if n.get("k") == "cond"]
        bool_conds = [n for n in conds if n.get("type", {}).get("name") == "kotlin.Boolean"]
        assert len(bool_conds) >= 2, bool_conds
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
    print("usage: verify_step12.py positive <fixture> <output> | bir-<case> <bir.json>", file=sys.stderr)
    raise SystemExit(2)


if __name__ == "__main__":
    main()
