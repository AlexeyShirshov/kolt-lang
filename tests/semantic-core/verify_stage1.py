#!/usr/bin/env python3
"""Structural assertions for the step-04 bound-model -> BIR -> CIR stage-1 path."""
import json
import sys
from pathlib import Path

CASES = {
    "add": {
        "fileClass": "AddKt",
        "function": "sum",
        "params": [("left", "Int"), ("right", "Int")],
        "ret": "Int",
        "callee": "Add",
        "owner": "TargetLib.MathOps",
        "assembly": "TargetLibrary",
        "clr_params": ["System.Int32", "System.Int32"],
        "clr_ret": "System.Int32",
        "arg_names": ["left", "right"],
        "arg_types": ["Int", "Int"],
        "native_key": (
            'QWRk:0:11:primitive:8:0:2:11:primitive:811:primitive:8|'
            '["TargetLibrary, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null","TargetLib.MathOps"]'
        ),
    },
    "choose-bool": {
        "fileClass": "ChooseBoolKt",
        "function": "byFlag",
        "params": [("flag", "Boolean")],
        "ret": "Int",
        "callee": "Choose",
        "owner": "TargetLib.MathOps",
        "assembly": "TargetLibrary",
        "clr_params": ["System.Boolean"],
        "clr_ret": "System.Int32",
        "arg_names": ["flag"],
        "arg_types": ["Boolean"],
        "native_key": (
            'Q2hvb3Nl:0:11:primitive:8:0:1:11:primitive:2|'
            '["TargetLibrary, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null","TargetLib.MathOps"]'
        ),
    },
}

LOGICAL_NAMES = {"Int": "kotlin.Int", "Boolean": "kotlin.Boolean", "Unit": "kotlin.Unit"}
PHYSICAL_NAMES = {"Int": "System.Int32", "Boolean": "System.Boolean", "Unit": "void"}


def fqn_name(node):
    assert node.get("t") == "fqn", node
    return node.get("name")


def check_bir(path, case_name):
    case = CASES[case_name]
    document = json.loads(Path(path).read_text())
    assert document["fileClass"] == case["fileClass"], document["fileClass"]
    assert document.get("fields") == [], "adapter BIR must not invent fields"
    methods = document.get("methods", [])
    assert len(methods) == 1, f"expected one function, found {len(methods)}"
    method = methods[0]
    assert method["name"] == case["function"]
    assert method["static"] is True
    assert method["vis"] == "public"
    params = method["params"]
    assert [p["name"] for p in params] == [p[0] for p in case["params"]]
    assert [fqn_name(p["type"]) for p in params] == [LOGICAL_NAMES[p[1]] for p in case["params"]]
    assert fqn_name(method["ret"]) == LOGICAL_NAMES[case["ret"]]
    body = method["body"]
    assert len(body) == 1 and body[0]["k"] == "return"
    call = body[0]["value"]
    assert call["k"] == "callStatic"
    assert fqn_name(call["ownerType"]) == case["owner"]
    assert call["ownerType"].get("assembly") == case["assembly"]
    assert call["method"] == case["callee"]
    assert [fqn_name(t) for t in call["sig"]] == [LOGICAL_NAMES[t] for t in case["arg_types"]]
    assert [fqn_name(t) for t in call["argTypes"]] == [LOGICAL_NAMES[t] for t in case["arg_types"]]
    assert fqn_name(call["ret"]) == LOGICAL_NAMES[case["ret"]]
    assert fqn_name(call["sty"]) == LOGICAL_NAMES[case["ret"]]
    args = call["args"]
    assert [a["k"] for a in args] == ["local"] * len(case["arg_names"])
    assert [a["name"] for a in args] == case["arg_names"]
    assert "declarationId" not in call, "CLR call must not carry a fabricated Kolt declaration identity"
    assert call["nativeMethodKey"] == case["native_key"], call["nativeMethodKey"]
    print(f"OK bir case={case_name} fileClass={case['fileClass']} callee={case['callee']} nativeKey=exact")


def check_cir(directory, case_name):
    case = CASES[case_name]
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    matches = []
    for path in files:
        document = json.loads(path.read_text())
        for method in document.get("methods", []):
            if method.get("name") == case["function"] and document.get("fileClass") == case["fileClass"]:
                matches.append((path, method))
    assert len(matches) == 1, f"expected one emitted CIR function, found {len(matches)}"
    path, method = matches[0]
    assert [p["name"] for p in method["params"]] == [p[0] for p in case["params"]]
    assert [fqn_name(p["type"]) for p in method["params"]] == [
        PHYSICAL_NAMES[p[1]] for p in case["params"]
    ]
    assert fqn_name(method["ret"]) == PHYSICAL_NAMES[case["ret"]]
    call = method["body"][0]["value"]
    assert call["k"] == "clrStatic", call["k"]
    assert fqn_name(call["type"]) == case["owner"]
    assert call["type"].get("assembly") == case["assembly"]
    assert call["method"] == case["callee"]
    assert "nativeMethodKey" not in call
    assert "argTypes" not in call
    member = call["memberRef"]
    assert member["kind"] == "method"
    assert member["assembly"] == case["assembly"]
    assert fqn_name(member["declaringType"]) == case["owner"]
    assert member["name"] == case["callee"]
    assert member["genericArity"] == 0
    assert fqn_name(member["returnType"]) == case["clr_ret"]
    assert member["callingConvention"] == "static"
    assert [fqn_name(t) for t in member["parameterTypes"]] == case["clr_params"]
    print(
        f"OK cir case={case_name} file={path.name} memberRef="
        f"{case['assembly']}:{case['owner']}.{case['callee']}"
        f"({','.join(case['clr_params'])}):{case['clr_ret']}"
    )


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("bir", "cir"):
        print("usage: verify_stage1.py bir <file.bir.json> <case> | cir <cir-dir> <case>", file=sys.stderr)
        sys.exit(2)
    mode, target, case_name = sys.argv[1], sys.argv[2], sys.argv[3]
    if case_name not in CASES:
        print(f"unknown case {case_name}", file=sys.stderr)
        sys.exit(2)
    if mode == "bir":
        check_bir(target, case_name)
    else:
        check_cir(target, case_name)


if __name__ == "__main__":
    main()
