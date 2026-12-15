#!/usr/bin/env python3
"""Structural assertions for the step-06 while/local/IntArray path (model, BIR, CIR)."""
import json
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')

INT_ARRAY_TYPE_DECL = "kotlin.IntArray|clr-physical-only|stdlib-classifier"
INT_ARRAY_CTOR_DECL = "kolt-declaration-v1:fdafaacf0927da3e42dbe0466a3a9ce40128ace7cf6f193430b7637be25e0658"
INT_ARRAY_SIZE_DECL = "kolt-declaration-v1:e9c94cea07a719931f64a2ae5ccf62c97ab3ec614b617778762008ac671fc84b"
INT_ARRAY_GET_DECL = "kolt-declaration-v1:752b229583b6c2107c3381093e2b43af95aca604a5e1a4b77cf8fc56ddb849d4"
INT_ARRAY_SET_DECL = "kolt-declaration-v1:29d623158356489cfe5cb31e35ec4758434e91c0e620e227547a6b573290d1e6"

CASES = {
    "sumSquares": {
        "param": "n",
        "size_token": "n",
        "locals": {"values": ("false", "IntArray"), "i": ("true", "Int"), "total": ("true", "Int")},
        "array_var": "values",
        "index_var": "i",
        "state_var": "total",
        "assign_targets": {"total", "i"},
        "array_get_count": 1,
        "return_kind": "name",
    },
    "windowSum": {
        "param": "seed",
        "size_token": "4",
        "locals": {"buffer": ("false", "IntArray"), "k": ("true", "Int")},
        "array_var": "buffer",
        "index_var": "k",
        "state_var": None,
        "assign_targets": {"k"},
        "array_get_count": 2,
        "return_kind": "binary",
    },
}

MODEL_PREFIXES = {
    "MODEL", "STDLIB", "FUNCTION", "PARAM", "LOCAL", "WHILE", "RETURN", "REF",
    "BINARY", "ASSIGN", "ARRAY_SET", "ARRAY_GET", "ARRAY_LEN", "ARRAY_NEW", "RESULT",
}


def fields(line):
    result = {}
    for match in FIELD_RE.finditer(line):
        result[match.group(1)] = match.group(3) if match.group(3) is not None else match.group(4)
    return result


def parse_span(text):
    start, length = text.split(":")
    return int(start), int(length)


def slice_source(source, text):
    start, length = parse_span(text)
    assert 0 <= start <= len(source), f"span start {start} outside source length {len(source)}"
    assert length >= 0 and start + length <= len(source), f"span {text} outside source"
    return source[start:start + length]


def collect(node, kind, result):
    if isinstance(node, dict):
        if node.get("k") == kind:
            result.append(node)
        for value in node.values():
            collect(value, kind, result)
    elif isinstance(node, list):
        for value in node:
            collect(value, kind, result)
    return result


def check_model(fixture_path, output_path, function_name, stdlib_path):
    case = CASES[function_name]
    source = fixture_path.read_text()
    raw_lines = output_path.read_text().splitlines()
    lines = []
    for raw in raw_lines:
        prefix = raw.split(" ", 1)[0]
        if prefix not in MODEL_PREFIXES:
            raise AssertionError(f"unexpected output line: {raw}")
        entry = {"prefix": prefix, "raw": raw}
        entry.update(fields(raw))
        lines.append(entry)

    results = [entry for entry in lines if entry["prefix"] == "RESULT"]
    assert len(results) == 1, "missing RESULT line"
    assert results[0]["bound"] == "true" and results[0]["diagnostics"] == "0", results[0]["raw"]
    assert not any(line.startswith("DIAGNOSTIC ") for line in raw_lines), "positive output carries diagnostics"

    def by_prefix(prefix):
        return [entry for entry in lines if entry["prefix"] == prefix]

    models = by_prefix("MODEL")
    assert len(models) == 1, "expected one MODEL line"
    assert models[0].get("path") == str(fixture_path), models[0]["raw"]

    stdlibs = by_prefix("STDLIB")
    assert len(stdlibs) == 1, f"expected one STDLIB line, found {len(stdlibs)}"
    stdlib = stdlibs[0]
    assert stdlib["type"] == "kotlin.IntArray", stdlib
    assert stdlib["assembly"] == "Kolt.Private.Stdlib", stdlib
    assert stdlib["assemblyVersion"] == "0.0.0.0", stdlib
    assert stdlib["sourcePath"] == stdlib_path, (stdlib["sourcePath"], stdlib_path)
    assert stdlib["typeDecl"] == INT_ARRAY_TYPE_DECL, stdlib["typeDecl"]
    assert stdlib["ctorDecl"] == INT_ARRAY_CTOR_DECL, stdlib["ctorDecl"]
    assert stdlib["sizeGetterDecl"] == INT_ARRAY_SIZE_DECL, stdlib["sizeGetterDecl"]
    assert stdlib["getDecl"] == INT_ARRAY_GET_DECL, stdlib["getDecl"]
    assert stdlib["setDecl"] == INT_ARRAY_SET_DECL, stdlib["setDecl"]

    functions = by_prefix("FUNCTION")
    assert len(functions) == 1, f"expected one FUNCTION line, found {len(functions)}"
    function = functions[0]
    decl = function["decl"]
    param_name = case["param"]
    assert function["name"] == function_name
    assert function["signature"] == f"{function_name}({param_name}: Int): Int", function["signature"]
    assert function["returnType"] == "Int"
    assert function["flowCanCompleteNormally"] == "false"
    assert slice_source(source, function["nameSpan"]) == function_name
    assert slice_source(source, function["span"]).lstrip().startswith("fun " + function_name)

    params = by_prefix("PARAM")
    assert len(params) == 1, f"expected one PARAM line, found {len(params)}"
    parameter = params[0]
    assert parameter["owner"] == decl
    assert parameter["name"] == param_name and parameter["type"] == "Int"
    assert slice_source(source, parameter["nameSpan"]) == param_name
    param_decl = parameter["decl"]

    locals_by_name = {}
    local_decls = set()
    for entry in by_prefix("LOCAL"):
        assert entry["owner"] == decl
        name = entry["name"]
        assert name not in locals_by_name, f"duplicate LOCAL {name}"
        locals_by_name[name] = entry
        assert name in case["locals"], f"unexpected LOCAL {name}"
        expected_mutable, expected_type = case["locals"][name]
        assert entry["mutable"] == expected_mutable, entry
        assert entry["type"] == expected_type, entry
        assert entry["decl"].startswith(decl + "/local@"), entry["decl"]
        assert entry["decl"] not in local_decls, f"duplicate local declaration identity {entry['decl']}"
        local_decls.add(entry["decl"])
        assert slice_source(source, entry["nameSpan"]) == name
        statement_text = slice_source(source, entry["span"])
        assert statement_text.startswith("val ") or statement_text.startswith("var "), statement_text
        assert entry["initSpan"] != "-" and slice_source(source, entry["initSpan"])
        assert entry["initType"] == expected_type, entry
        if entry["typeSpan"] != "-":
            assert name in slice_source(source, entry["span"])
    assert set(locals_by_name) == set(case["locals"]), (set(locals_by_name), set(case["locals"]))

    refs = by_prefix("REF")
    for entry in refs:
        assert entry["owner"] == decl
        assert slice_source(source, entry["span"]) == entry["name"]
        if entry["name"] == param_name:
            assert entry["kind"] == "parameter", entry
            assert entry["decl"] == param_decl, entry
        else:
            assert entry["kind"] == "local", entry
            assert entry["name"] in locals_by_name, entry
            assert entry["decl"] == locals_by_name[entry["name"]]["decl"], entry

    whiles = by_prefix("WHILE")
    assert len(whiles) == 1, f"expected one WHILE line, found {len(whiles)}"
    while_entry = whiles[0]
    assert while_entry["owner"] == decl
    assert while_entry["conditionType"] == "Boolean"
    assert while_entry["canCompleteNormally"] == "true"
    assert while_entry["bodyCanCompleteNormally"] == "true"
    assert slice_source(source, while_entry["span"]).startswith("while")

    array_new = by_prefix("ARRAY_NEW")
    assert len(array_new) == 1, f"expected one ARRAY_NEW line, found {len(array_new)}"
    new_entry = array_new[0]
    assert new_entry["owner"] == decl
    assert new_entry["resultType"] == "IntArray"
    assert new_entry["ownerType"] == "kotlin.IntArray"
    assert new_entry["typeDecl"] == INT_ARRAY_TYPE_DECL
    assert new_entry["ctorDecl"] == INT_ARRAY_CTOR_DECL
    assert new_entry["ctorSig"] == "IntArray(Int)"
    assert new_entry["sizeType"] == "Int"
    assert slice_source(source, new_entry["span"]) == f"IntArray({case['size_token']})"
    assert slice_source(source, new_entry["sizeSpan"]) == case["size_token"]

    array_len = by_prefix("ARRAY_LEN")
    assert len(array_len) == 1, f"expected one ARRAY_LEN line, found {len(array_len)}"
    len_entry = array_len[0]
    assert len_entry["owner"] == decl
    assert len_entry["receiverType"] == "IntArray"
    assert slice_source(source, len_entry["receiverSpan"]) == case["array_var"]
    assert len_entry["resultType"] == "Int"
    assert len_entry["member"] == "size"
    assert len_entry["getter"] == "get_size"
    assert len_entry["getterDecl"] == INT_ARRAY_SIZE_DECL
    assert len_entry["getterSig"] == "size: Int"
    assert slice_source(source, len_entry["span"]) == f"{case['array_var']}.size"

    array_sets = by_prefix("ARRAY_SET")
    assert len(array_sets) == 1, f"expected one ARRAY_SET line, found {len(array_sets)}"
    set_entry = array_sets[0]
    assert set_entry["owner"] == decl
    assert set_entry["arrayType"] == "IntArray"
    assert set_entry["indexType"] == "Int"
    assert set_entry["valueType"] == "Int"
    assert set_entry["elemType"] == "Int"
    assert set_entry["setDecl"] == INT_ARRAY_SET_DECL
    assert set_entry["setSig"] == "set(Int, Int): Unit"
    assert slice_source(source, set_entry["arraySpan"]) == case["array_var"]
    assert slice_source(source, set_entry["indexSpan"])
    assert slice_source(source, set_entry["valueSpan"])
    target_text = slice_source(source, set_entry["targetSpan"])
    assert target_text.startswith(f"{case['array_var']}[") and target_text.endswith("]"), target_text
    assert "[" in slice_source(source, set_entry["span"]) and "=" in slice_source(source, set_entry["span"])

    array_gets = by_prefix("ARRAY_GET")
    assert len(array_gets) == case["array_get_count"], (
        f"expected {case['array_get_count']} ARRAY_GET lines, found {len(array_gets)}"
    )
    for get_entry in array_gets:
        assert get_entry["owner"] == decl
        assert get_entry["arrayType"] == "IntArray"
        assert get_entry["indexType"] == "Int"
        assert get_entry["resultType"] == "Int"
        assert get_entry["elemType"] == "Int"
        assert get_entry["getDecl"] == INT_ARRAY_GET_DECL
        assert get_entry["getSig"] == "get(Int): Int"
        assert slice_source(source, get_entry["arraySpan"]) == case["array_var"]
        assert slice_source(source, get_entry["indexSpan"])
        assert slice_source(source, get_entry["span"]).startswith(f"{case['array_var']}[")

    assigns = by_prefix("ASSIGN")
    assert len(assigns) == len(case["assign_targets"]), (
        f"expected {len(case['assign_targets'])} ASSIGN lines, found {len(assigns)}"
    )
    assign_targets = set()
    for assign in assigns:
        assert assign["owner"] == decl
        target = assign["target"]
        assign_targets.add(target)
        assert target in locals_by_name, target
        assert assign["targetDecl"] == locals_by_name[target]["decl"], assign
        assert assign["targetType"] == "Int"
        assert assign["valueType"] == "Int"
        assert slice_source(source, assign["targetSpan"]) == target
        assert slice_source(source, assign["span"]).startswith(target)
    assert assign_targets == case["assign_targets"], assign_targets

    binaries = by_prefix("BINARY")
    assert binaries, "expected BINARY lines"
    operators = set()
    for entry in binaries:
        assert entry["owner"] == decl
        assert entry["lhsType"] == "Int" and entry["rhsType"] == "Int"
        operator = entry["op"]
        operators.add(operator)
        if operator in ("<", "<=", ">", ">=", "==", "!="):
            assert entry["type"] == "Boolean", entry
        else:
            assert entry["type"] == "Int", entry
        assert operator in slice_source(source, entry["span"]), entry
    assert "<" in operators and "+" in operators, operators
    if function_name == "sumSquares":
        assert "*" in operators, operators

    returns = by_prefix("RETURN")
    assert len(returns) == 1, f"expected one RETURN line, found {len(returns)}"
    return_entry = returns[0]
    assert return_entry["owner"] == decl
    assert return_entry["valueType"] == "Int"
    assert return_entry["valueKind"] == case["return_kind"], return_entry
    return_value_text = slice_source(source, return_entry["valueSpan"])
    if case["return_kind"] == "name":
        assert return_value_text == case["state_var"], return_value_text
    else:
        assert "+" in return_value_text and case["array_var"] in return_value_text, return_value_text

    print(
        f"OK step06 model fixture={fixture_path} function={function_name} "
        f"locals={len(locals_by_name)} array_set={len(array_sets)} array_get={len(array_gets)} "
        f"assign={len(assigns)}"
    )


def check_bir(bir_path, function_name, file_class, array_var, index_var, state_var, get_count, ctor_decl):
    document = json.loads(Path(bir_path).read_text())
    assert document["fileClass"] == file_class, document["fileClass"]
    methods = document.get("methods", [])
    assert len(methods) == 1, f"expected one method, found {len(methods)}"
    method = methods[0]
    assert method["name"] == function_name, method["name"]
    assert method["static"] is True and method["vis"] == "public"
    assert method.get("declarationId"), "method has no source declarationId"
    assert [p["name"] for p in method["params"]] == [CASES[function_name]["param"]]
    assert method["params"][0]["type"] == {"t": "fqn", "name": "kotlin.Int"}
    assert method["ret"] == {"t": "fqn", "name": "kotlin.Int"}
    body = method["body"]

    variables = {}
    for node in collect(body, "var", []):
        variables[node["name"]] = node
    assert array_var in variables, f"missing var {array_var}"
    array_var_node = variables[array_var]
    assert array_var_node["type"] == {"t": "fqn", "name": "kotlin.IntArray"}, array_var_node["type"]
    assert array_var_node["init"]["k"] == "new", array_var_node["init"]
    new_node = array_var_node["init"]
    assert new_node["type"] == {"t": "fqn", "name": "kotlin.IntArray"}
    assert new_node["argTypes"] == [{"t": "fqn", "name": "kotlin.Int"}]
    assert new_node["memberSignature"] == [{"t": "fqn", "name": "kotlin.Int"}]
    assert new_node["constructorDeclarationId"] == ctor_decl, new_node["constructorDeclarationId"]
    assert len(new_node["args"]) == 1, new_node["args"]
    assert index_var in variables, f"missing var {index_var}"
    assert variables[index_var]["type"] == {"t": "fqn", "name": "kotlin.Int"}
    assert variables[index_var]["init"]["k"] == "const" and variables[index_var]["init"]["value"] == 0
    if state_var is not None:
        assert state_var in variables, f"missing var {state_var}"
        assert variables[state_var]["type"] == {"t": "fqn", "name": "kotlin.Int"}
        assert variables[state_var]["init"]["k"] == "const" and variables[state_var]["init"]["value"] == 0

    whiles = collect(body, "while", [])
    assert len(whiles) == 1, f"expected one while, found {len(whiles)}"
    loop = whiles[0]
    condition = loop["cond"]
    assert condition["k"] == "binOp" and condition["op"] == "<", condition
    assert condition["lhs"]["k"] == "local" and condition["lhs"]["name"] == index_var
    assert condition["rhs"]["k"] == "arrayLen" and condition["rhs"]["array"]["k"] == "local"
    assert condition["rhs"]["array"]["name"] == array_var
    assert len(loop["body"]) >= 2, loop["body"]

    array_sets = collect(body, "arraySet", [])
    assert len(array_sets) == 1, f"expected one arraySet, found {len(array_sets)}"
    array_set = array_sets[0]
    assert array_set["array"]["k"] == "local" and array_set["array"]["name"] == array_var
    assert array_set["index"]["k"] == "local" and array_set["index"]["name"] == index_var
    assert array_set["elem"] == {"t": "fqn", "name": "kotlin.Int"}
    assert array_set["value"]["k"] == "binOp", array_set["value"]
    expr_statements = collect(body, "exprStmt", [])
    assert any(stmt.get("expr", {}).get("k") == "arraySet" for stmt in expr_statements), (
        "arraySet is not an expression statement"
    )

    array_gets = collect(body, "arrayGet", [])
    assert len(array_gets) == get_count, f"expected {get_count} arrayGet, found {len(array_gets)}"
    for get_node in array_gets:
        assert get_node["array"]["k"] == "local" and get_node["array"]["name"] == array_var
        assert get_node["elem"] == {"t": "fqn", "name": "kotlin.Int"}

    array_lengths = collect(body, "arrayLen", [])
    assert len(array_lengths) == 1, f"expected one arrayLen, found {len(array_lengths)}"
    assert array_lengths[0]["array"]["k"] == "local" and array_lengths[0]["array"]["name"] == array_var

    set_locals = collect(body, "setLocal", [])
    set_names = {node["name"] for node in set_locals}
    assert index_var in set_names, set_names
    if state_var is not None:
        assert state_var in set_names, set_names
    for node in set_locals:
        assert node["value"]["k"] != "", node

    returns = collect(body, "return", [])
    assert len(returns) == 1, f"expected one return, found {len(returns)}"
    return_value = returns[0].get("value")
    assert return_value is not None
    if state_var is not None:
        assert return_value["k"] == "local" and return_value["name"] == state_var, return_value
    else:
        assert return_value["k"] == "binOp" and return_value["op"] == "+", return_value
        nested_gets = collect(return_value, "arrayGet", [])
        assert len(nested_gets) == get_count, nested_gets

    raw = Path(bir_path).read_text()
    assert "nativeMethodKey" not in raw, "step-06 BIR must not carry CLR native keys"
    assert "callStatic" not in raw, "step-06 BIR must not carry callStatic nodes"
    print(
        f"OK step06 bir method={function_name} fileClass={file_class} "
        f"while={len(whiles)} arraySet={len(array_sets)} arrayGet={len(array_gets)} "
        f"ctorDecl={new_node['constructorDeclarationId']}"
    )


def check_cir(directory, function_name, file_class, array_var, index_var, state_var, get_count):
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    matches = []
    for path in files:
        document = json.loads(path.read_text())
        for method in document.get("methods", []):
            if method.get("name") == function_name and document.get("fileClass") == file_class:
                matches.append((path, method))
    assert len(matches) == 1, f"expected one CIR method, found {len(matches)}"
    path, method = matches[0]
    assert method["params"][0]["type"] == {"t": "fqn", "name": "System.Int32"}
    assert method["ret"] == {"t": "fqn", "name": "System.Int32"}
    body = method["body"]

    variables = {}
    for node in collect(body, "var", []):
        variables[node["name"]] = node
    assert array_var in variables, f"missing CIR var {array_var}"
    assert variables[array_var]["type"] == {
        "t": "array",
        "elem": {"t": "fqn", "name": "System.Int32"},
    }, variables[array_var]["type"]
    init = variables[array_var]["init"]
    assert init["k"] == "newArraySized", init
    assert init["elem"] == {"t": "fqn", "name": "System.Int32"}
    assert index_var in variables and variables[index_var]["type"] == {"t": "fqn", "name": "System.Int32"}
    if state_var is not None:
        assert state_var in variables and variables[state_var]["type"] == {"t": "fqn", "name": "System.Int32"}

    whiles = collect(body, "while", [])
    assert len(whiles) == 1, f"expected one CIR while, found {len(whiles)}"
    condition = whiles[0]["cond"]
    assert condition["k"] == "binOp" and condition["op"] == "<"
    assert condition["lhs"]["k"] == "local" and condition["lhs"]["name"] == index_var
    assert condition["rhs"]["k"] == "arrayLen" and condition["rhs"]["array"]["k"] == "local"
    assert condition["rhs"]["array"]["name"] == array_var

    array_sets = collect(body, "arraySet", [])
    assert len(array_sets) == 1, f"expected one CIR arraySet, found {len(array_sets)}"
    assert array_sets[0]["array"]["k"] == "local" and array_sets[0]["array"]["name"] == array_var
    assert array_sets[0]["index"]["k"] == "local" and array_sets[0]["index"]["name"] == index_var
    assert array_sets[0]["elem"] == {"t": "fqn", "name": "System.Int32"}

    array_gets = collect(body, "arrayGet", [])
    assert len(array_gets) == get_count, f"expected {get_count} CIR arrayGet, found {len(array_gets)}"
    for get_node in array_gets:
        assert get_node["array"]["k"] == "local" and get_node["array"]["name"] == array_var
        assert get_node["elem"] == {"t": "fqn", "name": "System.Int32"}

    array_lengths = collect(body, "arrayLen", [])
    assert len(array_lengths) == 1, f"expected one CIR arrayLen, found {len(array_lengths)}"
    assert array_lengths[0]["array"]["k"] == "local" and array_lengths[0]["array"]["name"] == array_var

    set_locals = collect(body, "setLocal", [])
    set_names = {node["name"] for node in set_locals}
    assert index_var in set_names, set_names
    if state_var is not None:
        assert state_var in set_names, set_names

    assert collect(method, "callStatic", []) == [], "CIR carries a callStatic node"
    assert collect(method, "callInstance", []) == [], "CIR carries a callInstance node"
    assert collect(method, "exprStmt", []) != [], "CIR has no expression statement for arraySet"
    print(
        f"OK step06 cir method={function_name} file={path.name} while={len(whiles)} "
        f"arraySet={len(array_sets)} arrayGet={len(array_gets)}"
    )


def check_il(inspect_log, type_name, method_name):
    raw = Path(inspect_log).read_text()
    line = None
    marker = f"IL type={type_name} method={method_name} bytes="
    for candidate in raw.splitlines():
        if candidate.startswith(marker):
            line = candidate
            break
    assert line is not None, f"missing IL line for {type_name}.{method_name}"
    il = bytes.fromhex(line[len(marker):].strip())
    assert len(il) > 0, "empty IL"
    assert il[-1] == 0x2A, "method does not end with ret"
    assert 0x8D in il, "missing newarr opcode"
    assert 0x8E in il, "missing ldlen opcode"
    assert 0x9E in il, "missing stelem.i4 opcode"
    assert 0x94 in il, "missing ldelem.i4 opcode"
    backward = False
    for i in range(len(il) - 4):
        if il[i] == 0x38:
            offset = int.from_bytes(il[i + 1:i + 5], "little", signed=True)
            if offset < 0:
                backward = True
    assert backward, "missing backward branch in loop body"
    assert "MEMBERREF parent=kotlin.IntArray" not in raw, "IntArray lowered as a MemberRef call"
    assert "CALLTOKEN type=" + type_name + " method=" + method_name not in raw, (
        "loop/array method unexpectedly contains a call token"
    )
    print(
        f"OK step06 il type={type_name} method={method_name} bytes={len(il)} "
        f"newarr=8d ldlen=8e stelem=9e ldelem=94 backward_branch=true"
    )


def main():
    if len(sys.argv) < 2:
        print(
            "usage: verify_step06.py model <fixture> <output> <function> <stdlib-ref-path> | "
            "bir <bir.json> <function> <file-class> <array-var> <index-var> <state-var|-> <get-count> <ctor-decl> | "
            "cir <cir-dir> <function> <file-class> <array-var> <index-var> <state-var|-> <get-count> | "
            "il <inspect-log> <type> <method>",
            file=sys.stderr,
        )
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "model" and len(sys.argv) == 6:
        check_model(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], sys.argv[5])
    elif mode == "bir" and len(sys.argv) == 10:
        state_var = sys.argv[7]
        if state_var == "-":
            state_var = None
        check_bir(
            sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6],
            state_var, int(sys.argv[8]), sys.argv[9],
        )
    elif mode == "cir" and len(sys.argv) == 9:
        state_var = sys.argv[7]
        if state_var == "-":
            state_var = None
        check_cir(
            Path(sys.argv[2]), sys.argv[3], sys.argv[4],
            sys.argv[5], sys.argv[6], state_var, int(sys.argv[8]),
        )
    elif mode == "il" and len(sys.argv) == 5:
        check_il(Path(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        print("invalid arguments", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
