#!/usr/bin/env python3
"""Structural assertions for the step-05 branching/recursion path (model, BIR, CIR)."""
import json
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')

COMPARISON_OPS = {"<", "<=", ">", ">="}
ARITHMETIC_OPS = {"+", "-", "*", "/", "%"}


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


def bool_default(parsed):
    return parsed


def check_model(fixture_path, output_path, function_name, param_name, expected_if, expected_calls):
    source = fixture_path.read_text()
    lines = output_path.read_text().splitlines()
    assert any(line == "RESULT bound=true diagnostics=0" for line in lines), "missing RESULT bound=true"
    assert not any(line.startswith("DIAGNOSTIC ") for line in lines), "positive output carries diagnostics"

    functions = []
    params = []
    ifs = []
    binaries = []
    kotlin_calls = []
    args = []
    refs = []
    returns = []
    current = None
    for raw in lines:
        if raw.startswith("MODEL "):
            continue
        if raw.startswith("FUNCTION "):
            current = fields(raw)
            functions.append(current)
        elif raw.startswith("PARAM "):
            params.append(fields(raw))
        elif raw.startswith("IF "):
            ifs.append(fields(raw))
        elif raw.startswith("BINARY "):
            binaries.append(fields(raw))
        elif raw.startswith("KOTLIN_CALL "):
            kotlin_calls.append(fields(raw))
        elif raw.startswith("ARG "):
            args.append(fields(raw))
        elif raw.startswith("REF "):
            refs.append(fields(raw))
        elif raw.startswith("RETURN "):
            returns.append(fields(raw))
        elif raw.startswith("RESULT "):
            continue
        else:
            raise AssertionError(f"unexpected output line: {raw}")

    assert len(functions) == 1, f"expected one function, found {len(functions)}"
    function = functions[0]
    decl = function["decl"]
    assert function["name"] == function_name
    assert function["returnType"] == "Int"
    assert function["signature"] == f"{function_name}({param_name}: Int): Int", function["signature"]
    assert function["flowCanCompleteNormally"] == "false", function["flowCanCompleteNormally"]
    assert slice_source(source, function["nameSpan"]) == function_name
    assert slice_source(source, function["span"]).lstrip().startswith("fun " + function_name)

    assert len(params) == 1, f"expected one parameter, found {len(params)}"
    parameter = params[0]
    assert parameter["name"] == param_name and parameter["type"] == "Int"
    assert parameter["owner"] == decl
    assert slice_source(source, parameter["nameSpan"]) == param_name
    param_decl = parameter["decl"]

    assert len(ifs) == expected_if, f"expected {expected_if} IF lines, found {len(ifs)}"
    for entry in ifs:
        assert entry["owner"] == decl
        assert entry["conditionType"] == "Boolean"
        assert entry["hasElse"] == "false"
        assert entry["thenCanCompleteNormally"] == "false"
        assert entry["elseCanCompleteNormally"] == "-"
        assert slice_source(source, entry["span"]).startswith("if")

    for entry in binaries:
        op = entry["op"]
        assert entry["owner"] == decl
        assert entry["lhsType"] == "Int" and entry["rhsType"] == "Int"
        if op in COMPARISON_OPS:
            assert entry["type"] == "Boolean", entry
        elif op in ARITHMETIC_OPS:
            assert entry["type"] == "Int", entry
        else:
            raise AssertionError(f"unexpected operator {op}")
        span_text = slice_source(source, entry["span"])
        assert op in span_text, f"operator {op} not in span text {span_text!r}"

    assert len(kotlin_calls) == expected_calls, (
        f"expected {expected_calls} KOTLIN_CALL lines, found {len(kotlin_calls)}"
    )
    for call in kotlin_calls:
        assert call["owner"] == decl
        assert call["callee"] == function_name
        assert call["decl"] == decl, (
            f"recursive call decl {call['decl']} != function decl {decl}"
        )
        assert call["signature"] == f"{function_name}({param_name}: Int): Int"
        assert call["argTypes"] == "Int"
        assert slice_source(source, call["span"]).startswith(function_name + "(")
        call_args = [entry for entry in args if entry["callSpan"] == call["span"]]
        assert len(call_args) == 1, f"expected one argument for call {call['span']}"
        assert call_args[0]["owner"] == decl
        assert call_args[0]["type"] == "Int"
        slice_source(source, call_args[0]["span"])

    assert len(returns) >= 2, f"expected at least two returns, found {len(returns)}"
    base_return = None
    binary_return = None
    for entry in returns:
        assert entry["owner"] == decl
        return_text = slice_source(source, entry["span"])
        assert "return" in return_text
        if entry["valueKind"] in ("name", "int"):
            base_return = entry
        elif entry["valueKind"] == "binary":
            binary_return = entry
    assert base_return is not None, "missing base-branch name/int return"
    assert binary_return is not None, "missing recursive binary return"
    value_text = slice_source(source, base_return["valueSpan"])
    if base_return["valueKind"] == "name":
        assert value_text == param_name
        matching_refs = [entry for entry in refs if entry["span"] == base_return["valueSpan"]]
        assert len(matching_refs) == 1, f"name return has {len(matching_refs)} REF lines"
        reference = matching_refs[0]
        assert reference["name"] == param_name
        assert reference["decl"] == param_decl, f"REF decl {reference['decl']} != PARAM decl {param_decl}"
        assert reference["kind"] == "parameter" and reference["owner"] == decl
    else:
        assert value_text == base_return["literal"], (
            f"literal return span {value_text!r} != literal {base_return['literal']!r}"
        )
    recursive_text = slice_source(source, binary_return["valueSpan"])
    assert function_name in recursive_text, f"recursive return text {recursive_text!r}"
    assert "+" in recursive_text, f"recursive return text {recursive_text!r}"
    binary_spans = {entry["span"] for entry in binaries}
    assert binary_return["valueSpan"] in binary_spans

    print(
        f"OK model fixture={fixture_path} function={function_name} if={len(ifs)} "
        f"binary={len(binaries)} kotlin_calls={len(kotlin_calls)} returns={len(returns)}"
    )


def collect_calls(node, result):
    if isinstance(node, dict):
        if node.get("k") == "callStatic":
            result.append(node)
        for value in node.values():
            collect_calls(value, result)
    elif isinstance(node, list):
        for value in node:
            collect_calls(value, result)


def check_bir(bir_path, function_name, file_class, param_name, expected_calls):
    document = json.loads(Path(bir_path).read_text())
    assert document["fileClass"] == file_class
    methods = document.get("methods", [])
    assert len(methods) == 1, f"expected one method, found {len(methods)}"
    method = methods[0]
    assert method["name"] == function_name
    assert method["static"] is True and method["vis"] == "public"
    declaration_id = method.get("declarationId")
    assert declaration_id, "method has no source declarationId"
    assert [p["name"] for p in method["params"]] == [param_name]
    assert all(p["type"] == {"t": "fqn", "name": "kotlin.Int"} for p in method["params"])
    assert method["ret"] == {"t": "fqn", "name": "kotlin.Int"}
    body = method["body"]
    assert body[0]["k"] == "if", body[0]["k"]
    branches = body[0]["branches"]
    assert len(branches) == 1
    branch = branches[0]
    assert branch["cond"]["k"] == "binOp"
    assert branch["cond"]["op"] in COMPARISON_OPS
    assert branch["cond"]["lhs"]["k"] == "local" and branch["cond"]["lhs"]["name"] == param_name
    branch_returns = [entry for entry in branch["body"] if entry["k"] == "return"]
    assert len(branch_returns) == 1, "base branch has no return"
    final = body[-1]
    assert final["k"] == "return"
    assert final["value"]["k"] == "binOp"
    assert final["value"]["op"] in ARITHMETIC_OPS
    calls = []
    collect_calls(document, calls)
    assert len(calls) == expected_calls, f"expected {expected_calls} calls, found {len(calls)}"
    for call in calls:
        assert call["owner"] == {"t": "fqn", "name": file_class}, call["owner"]
        assert call["method"] == function_name
        assert call["declarationId"] == declaration_id, (
            f"call declarationId {call['declarationId']} != method declarationId {declaration_id}"
        )
        assert call["sig"] == [{"t": "fqn", "name": "kotlin.Int"}]
        assert call["sty"] == {"t": "fqn", "name": "kotlin.Int"}
        assert "nativeMethodKey" not in call, "local call must not carry a CLR nativeMethodKey"
    raw = Path(bir_path).read_text()
    assert "nativeMethodKey" not in raw, "branching/recursion BIR must not carry CLR native keys"
    print(
        f"OK bir method={function_name} decl={declaration_id} calls={len(calls)} "
        f"if_branches={len(branches)}"
    )


def check_cir(directory, function_name, file_class, expected_calls):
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
    assert method["body"][0]["k"] == "if"
    calls = []
    collect_calls(method, calls)
    assert len(calls) == expected_calls, f"expected {expected_calls} CIR calls, found {len(calls)}"
    for call in calls:
        assert call["method"] == function_name
        assert call["owner"] == {"t": "fqn", "name": file_class}
        assert "localMethodDefinitionSlot" in call, "recursive call did not bind to the local MethodDef slot"
        assert "memberRef" not in call, "recursive call was lowered as an external MemberRef"
    print(
        f"OK cir method={function_name} file={path.name} calls={len(calls)} "
        f"local_slot={calls[0]['localMethodDefinitionSlot']}"
    )


def main():
    if len(sys.argv) < 2:
        print(
            "usage: verify_step05.py model <fixture> <output> <function> <param> <expected-if> <expected-calls> | "
            "bir <bir.json> <function> <file-class> <param> <expected-calls> | "
            "cir <cir-dir> <function> <file-class> <expected-calls>",
            file=sys.stderr,
        )
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "model" and len(sys.argv) == 8:
        check_model(
            Path(sys.argv[2]),
            Path(sys.argv[3]),
            sys.argv[4],
            sys.argv[5],
            int(sys.argv[6]),
            int(sys.argv[7]),
        )
    elif mode == "bir" and len(sys.argv) == 7:
        check_bir(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]))
    elif mode == "cir" and len(sys.argv) == 6:
        check_cir(Path(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        print("invalid arguments", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
