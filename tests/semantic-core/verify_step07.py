#!/usr/bin/env python3
"""Structural assertions for the step-07 multi-file/two-package println(Int) path."""
import json
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')

PRINTLN_DECL = "kolt-declaration-v1:89d6c8c19b0e063a713d71e45b8f053333e0abd81e1d1a6dd264c85c8995439b"
INTARRAY_TYPE_DECL = "kotlin.IntArray|clr-physical-only|stdlib-classifier"
INTARRAY_CTOR_DECL = "kolt-declaration-v1:fdafaacf0927da3e42dbe0466a3a9ce40128ace7cf6f193430b7637be25e0658"

MODEL_PREFIXES = {
    "MODEL", "STDLIB", "STDLIB_FUNCTION", "SOURCE_IMPORT", "STDLIB_IMPORT",
    "FUNCTION", "PARAM", "LOCAL", "WHILE", "RETURN", "REF", "BINARY",
    "ASSIGN", "ARRAY_SET", "ARRAY_GET", "ARRAY_LEN", "ARRAY_NEW",
    "EXPR_STMT", "STDLIB_CALL", "STDLIB_ARG", "KOTLIN_CALL", "ARG", "RESULT",
    "DIAGNOSTIC",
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


def parse_output(text):
    entries = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        prefix = raw.split(" ", 1)[0]
        if prefix not in MODEL_PREFIXES:
            raise AssertionError(f"unexpected output line: {raw}")
        entry = {"prefix": prefix, "raw": raw}
        entry.update(fields(raw))
        if prefix == "DIAGNOSTIC":
            marker = " message="
            entry["message"] = raw.split(marker, 1)[1] if marker in raw else ""
        entries.append(entry)
    return entries


def collect_calls(node, kind, result):
    if isinstance(node, dict):
        if node.get("k") == kind:
            result.append(node)
        for value in node.values():
            collect_calls(value, kind, result)
    elif isinstance(node, list):
        for value in node:
            collect_calls(value, kind, result)
    return result


def check_model(main_path, math_path, output_path, private_stdlib):
    main_path = Path(main_path)
    math_path = Path(math_path)
    output_path = Path(output_path)
    private_stdlib = Path(private_stdlib)
    main_source = main_path.read_text()
    math_source = math_path.read_text()
    entries = parse_output(output_path.read_text())
    assert not any(entry["prefix"] == "DIAGNOSTIC" for entry in entries), "positive output carries diagnostics"
    results = [entry for entry in entries if entry["prefix"] == "RESULT"]
    assert len(results) == 1 and results[0]["bound"] == "true" and results[0]["diagnostics"] == "0", results

    def by_prefix(prefix):
        return [entry for entry in entries if entry["prefix"] == prefix]

    models = by_prefix("MODEL")
    assert len(models) == 2, f"expected two MODEL lines, found {len(models)}"
    assert models[0]["path"] == str(main_path) and models[0]["package"] == "app", models[0]
    assert models[1]["path"] == str(math_path) and models[1]["package"] == "math", models[1]

    functions = by_prefix("FUNCTION")
    by_name = {entry["name"]: entry for entry in functions}
    assert set(by_name) == {"main", "sumSquares"}, by_name
    main_fn = by_name["main"]
    math_fn = by_name["sumSquares"]
    assert main_fn["logicalName"] == "app.main"
    assert main_fn["signature"] == "app.main(): Unit"
    assert main_fn["returnType"] == "Unit"
    assert slice_source(main_source, main_fn["span"]).lstrip().startswith("fun main(): Unit")
    assert math_fn["logicalName"] == "math.sumSquares"
    assert math_fn["returnType"] == "Int"
    assert math_fn["signature"].startswith("math.sumSquares(")
    assert math_fn["signature"].endswith(": Int")
    assert slice_source(math_source, math_fn["span"]).lstrip().startswith("fun sumSquares(")

    source_imports = by_prefix("SOURCE_IMPORT")
    assert len(source_imports) == 1, f"expected one SOURCE_IMPORT line, found {len(source_imports)}"
    source_import = source_imports[0]
    assert source_import["path"] == "math.sumSquares"
    assert "math.sumSquares" in slice_source(main_source, source_import["span"])
    assert source_import["simpleName"] == "sumSquares"
    assert source_import["targetDecl"] == math_fn["decl"]
    assert source_import["targetLogical"] == "math.sumSquares"
    assert source_import["targetPath"] == str(math_path)
    assert source_import["targetPackage"] == "math"

    stdlib_functions = by_prefix("STDLIB_FUNCTION")
    assert len(stdlib_functions) == 1, f"expected one STDLIB_FUNCTION line, found {len(stdlib_functions)}"
    declaration = stdlib_functions[0]
    assert declaration["logicalName"] == "kotlin.io.println"
    assert declaration["logicalSignature"] == "kotlin.io.println(message: Any?): Unit", declaration
    assert declaration["name"] == "println"
    assert declaration["package"] == "kotlin.io"
    assert declaration["owner"] == "kotlin.io.ConsoleKt"
    assert declaration["method"] == "println"
    assert declaration["decl"] == PRINTLN_DECL
    assert declaration["assembly"] == "Kolt.Private.Stdlib"
    assert declaration["assemblyVersion"] == "0.0.0.0"
    assert Path(declaration["sourcePath"]) == private_stdlib
    assert declaration["clrSignature"] == "println(kotlin.Any): System.Void"
    assert declaration["returnType"] == "Unit"

    stdlib = by_prefix("STDLIB")
    assert len(stdlib) == 1, f"expected one STDLIB line, found {len(stdlib)}"
    assert stdlib[0]["type"] == "kotlin.IntArray"
    assert stdlib[0]["typeDecl"] == INTARRAY_TYPE_DECL
    assert stdlib[0]["ctorDecl"] == INTARRAY_CTOR_DECL
    assert Path(stdlib[0]["sourcePath"]) == private_stdlib

    expr_stmts = by_prefix("EXPR_STMT")
    assert len(expr_stmts) == 1, f"expected one EXPR_STMT line, found {len(expr_stmts)}"
    expr_stmt = expr_stmts[0]
    assert expr_stmt["owner"] == main_fn["decl"]
    assert expr_stmt["type"] == "Unit"
    assert slice_source(main_source, expr_stmt["span"]) == "println(sumSquares(10))"

    stdlib_calls = by_prefix("STDLIB_CALL")
    assert len(stdlib_calls) == 1, f"expected one STDLIB_CALL line, found {len(stdlib_calls)}"
    stdlib_call = stdlib_calls[0]
    assert stdlib_call["owner"] == main_fn["decl"]
    assert stdlib_call["callee"] == "println"
    assert stdlib_call["decl"] == PRINTLN_DECL
    assert stdlib_call["logicalName"] == "kotlin.io.println"
    assert stdlib_call["logicalSignature"] == "kotlin.io.println(message: Any?): Unit"
    assert stdlib_call["assembly"] == "Kolt.Private.Stdlib"
    assert stdlib_call["assemblyVersion"] == "0.0.0.0"
    assert Path(stdlib_call["sourcePath"]) == private_stdlib
    assert stdlib_call["clrOwner"] == "kotlin.io.ConsoleKt"
    assert stdlib_call["clrMethod"] == "println"
    assert stdlib_call["clrSignature"] == "println(kotlin.Any): System.Void"
    assert stdlib_call["argTypes"] == "Any?"
    assert slice_source(main_source, stdlib_call["span"]) == "println(sumSquares(10))"

    stdlib_args = by_prefix("STDLIB_ARG")
    assert len(stdlib_args) == 1, f"expected one STDLIB_ARG line, found {len(stdlib_args)}"
    stdlib_arg = stdlib_args[0]
    assert stdlib_arg["owner"] == main_fn["decl"]
    assert stdlib_arg["callSpan"] == stdlib_call["span"]
    assert stdlib_arg["index"] == "0"
    assert stdlib_arg["type"] == "Int"
    assert stdlib_arg["kind"] == "kotlin_call"
    assert slice_source(main_source, stdlib_arg["span"]) == "sumSquares(10)"

    kotlin_calls = by_prefix("KOTLIN_CALL")
    assert len(kotlin_calls) == 1, f"expected one KOTLIN_CALL line, found {len(kotlin_calls)}"
    kotlin_call = kotlin_calls[0]
    assert kotlin_call["owner"] == main_fn["decl"]
    assert kotlin_call["callee"] == "sumSquares"
    assert kotlin_call["decl"] == math_fn["decl"]
    assert kotlin_call["signature"].startswith("math.sumSquares(")
    assert kotlin_call["signature"].endswith(": Int")
    assert kotlin_call["argTypes"] == "Int"
    assert slice_source(main_source, kotlin_call["span"]) == "sumSquares(10)"

    args = by_prefix("ARG")
    assert len(args) == 1, f"expected one ARG line, found {len(args)}"
    arg = args[0]
    assert arg["owner"] == main_fn["decl"]
    assert arg["callSpan"] == kotlin_call["span"]
    assert arg["index"] == "0"
    assert arg["type"] == "Int"
    assert arg["kind"] == "int" and arg["literal"] == "10"
    assert slice_source(main_source, arg["span"]) == "10"
    print(
        f"OK step07 model main={main_fn['decl']} crossCall={math_fn['decl']} "
        f"stdlib={PRINTLN_DECL} import={source_import['targetDecl']}"
    )


def find_bir(directory, file_class):
    matches = []
    for path in sorted(Path(directory).glob("*.bir.json")):
        document = json.loads(path.read_text())
        if document.get("fileClass") == file_class:
            matches.append((path, document))
    assert len(matches) == 1, f"expected one BIR file for {file_class}, found {len(matches)}"
    return matches[0]


def check_bir(directory, main_path):
    main_file, main_doc = find_bir(directory, "app.MainKt")
    math_file, math_doc = find_bir(directory, "math.MathKt")
    assert main_file.name == "main.bir.json", main_file.name
    assert math_file.name == "math.bir.json", math_file.name
    assert main_doc["fields"] == [] and math_doc["fields"] == []
    assert len(main_doc["methods"]) == 1 and len(math_doc["methods"]) == 1
    main_method = main_doc["methods"][0]
    math_method = math_doc["methods"][0]
    assert main_method["name"] == "main"
    assert main_method["static"] is True and main_method["vis"] == "public"
    assert main_method["params"] == []
    assert main_method["ret"] == {"t": "fqn", "name": "kotlin.Unit"}
    assert main_method["entryPoint"] is True
    assert main_method["declarationId"].startswith(f"kolt-source-v1:{main_path}#app.main@")
    assert math_method["name"] == "sumSquares"
    assert math_method["static"] is True and math_method["vis"] == "public"
    assert math_method["ret"] == {"t": "fqn", "name": "kotlin.Int"}
    assert math_method["declarationId"].startswith(f"kolt-source-v1:{Path(main_path).parent}/math.kolt#math.sumSquares@")

    body = main_method["body"]
    assert len(body) == 1 and body[0]["k"] == "exprStmt", body
    println_call = body[0]["expr"]
    assert println_call["k"] == "callStatic"
    assert println_call.get("owner") is None
    assert println_call["method"] == "println"
    assert println_call["declarationId"] == PRINTLN_DECL
    assert println_call["sig"] == [{"t": "nullable", "of": {"t": "fqn", "name": "kotlin.Any"}}]
    assert println_call["sty"] == {"t": "fqn", "name": "kotlin.Unit"}
    assert "nativeMethodKey" not in println_call
    assert len(println_call["args"]) == 1
    cross_call = println_call["args"][0]
    assert cross_call["k"] == "callStatic"
    assert cross_call["owner"] == {"t": "fqn", "name": "math.MathKt"}
    assert cross_call["method"] == "sumSquares"
    assert cross_call["declarationId"] == math_method["declarationId"]
    assert cross_call["sig"] == [{"t": "fqn", "name": "kotlin.Int"}]
    assert cross_call["sty"] == {"t": "fqn", "name": "kotlin.Int"}
    assert "nativeMethodKey" not in cross_call
    assert len(cross_call["args"]) == 1
    assert cross_call["args"][0]["k"] == "const" and cross_call["args"][0]["value"] == 10

    math_raw = math_file.read_text()
    assert "nativeMethodKey" not in math_raw
    assert "callStatic" not in math_raw
    print(
        f"OK step07 bir files={main_file.name},{math_file.name} mainEntryPoint=True "
        f"crossCallDecl={math_method['declarationId']} printlnDecl={PRINTLN_DECL}"
    )


def check_cir(directory):
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    main_matches = []
    math_methods = []
    for path in files:
        document = json.loads(path.read_text())
        if document.get("fileClass") == "app.MainKt":
            for method in document.get("methods", []):
                if method.get("name") == "main":
                    main_matches.append((path, method))
        if document.get("fileClass") == "math.MathKt":
            math_methods.extend(method for method in document.get("methods", []) if method.get("name") == "sumSquares")
    assert len(main_matches) == 1, f"expected one CIR main, found {len(main_matches)}"
    assert len(math_methods) == 1, f"expected one CIR sumSquares, found {len(math_methods)}"
    path, method = main_matches[0]
    assert method["params"] == []
    assert method["ret"] == {"t": "fqn", "name": "void"}
    body = method["body"]
    assert len(body) == 1 and body[0]["k"] == "exprStmt"
    println_call = body[0]["expr"]
    assert println_call["k"] == "callStatic"
    assert println_call["method"] == "println"
    assert println_call["owner"]["name"] == "kotlin.io.ConsoleKt"
    assert println_call["owner"]["assembly"] == "Kolt.Stdlib"
    member = println_call["memberRef"]
    assert member["kind"] == "method"
    assert member["assembly"] == "Kolt.Stdlib"
    assert member["declaringType"] == {"t": "fqn", "name": "kotlin.io.ConsoleKt"}
    assert member["name"] == "println"
    assert member["callingConvention"] == "static"
    assert member["returnType"] == {"t": "fqn", "name": "void"}
    assert member["parameterTypes"] == [{"t": "fqn", "name": "System.Object"}]
    assert "localMethodDefinitionSlot" not in println_call

    calls = []
    collect_calls(method, "callStatic", calls)
    cross_calls = [call for call in calls if call.get("method") == "sumSquares"]
    assert len(cross_calls) == 1, f"expected one cross-file sumSquares call, found {len(cross_calls)}"
    cross_call = cross_calls[0]
    assert "localMethodDefinitionSlot" in cross_call, "cross-file call did not bind to local MethodDef slot"
    assert "memberRef" not in cross_call, "cross-file call lowered as external MemberRef"
    math_method = math_methods[0]
    assert math_method["params"][0]["type"] == {"t": "fqn", "name": "System.Int32"}
    assert math_method["ret"] == {"t": "fqn", "name": "System.Int32"}
    print(
        f"OK step07 cir file={path.name} crossLocalSlot={cross_call['localMethodDefinitionSlot']} "
        f"printlnMemberRef=Kolt.Stdlib:kotlin.io.ConsoleKt.println(System.Object):void"
    )


def check_il(inspect_path):
    text = Path(inspect_path).read_text()
    lines = set(text.splitlines())
    assert "METHOD type=app.MainKt name=main sig=():System.Void" in lines, text
    assert "METHOD type=math.MathKt name=sumSquares sig=(System.Int32):System.Int32" in lines, text
    assert "METHOD type=app.MainKt name=Main sig=(System.String[]):System.Void" in lines, text
    assert any(
        line.startswith("CALLTOKEN type=app.MainKt method=main ")
        and "target=sumSquares" in line
        for line in lines
    ), "missing direct cross-file sumSquares call token"
    assert not any(
        line.startswith("MEMBERREF parent=math.MathKt name=sumSquares")
        for line in lines
    ), "cross-file call emitted as MemberRef instead of direct MethodDef"
    assert any(
        line.startswith("CALLTOKEN type=app.MainKt method=main ")
        and "target=kotlin.io.ConsoleKt.println" in line
        and "sig=(System.Object):System.Void" in line
        for line in lines
    ), "missing println call token"
    assert "MEMBERREF parent=kotlin.io.ConsoleKt name=println sig=(System.Object):System.Void" in lines
    assert any(line.startswith("REFASM name=Kolt.Stdlib version=0.0.0.0") for line in lines)
    print("OK step07 il crossCall=directMethodDef println=Kolt.Stdlib:kotlin.io.ConsoleKt.println")


def check_negative(output_path, expected_id, expected_token, expected_message, source_paths):
    source_map = {str(Path(path)): Path(path).read_text() for path in source_paths}
    raw = Path(output_path).read_text()
    entries = parse_output(raw)
    diagnostics = [entry for entry in entries if entry["prefix"] == "DIAGNOSTIC"]
    results = [entry for entry in entries if entry["prefix"] == "RESULT"]
    assert len(results) == 1 and results[0]["bound"] == "false", results
    assert results[0]["diagnostics"] == str(len(diagnostics))
    assert not any(entry["prefix"] in ("MODEL", "FUNCTION", "STDLIB_FUNCTION", "EXPR_STMT") for entry in entries)
    assert diagnostics, "negative output has no DIAGNOSTIC lines"
    matching = []
    for diagnostic in diagnostics:
        location_path, location_line, location_col = diagnostic["location"].rsplit(":", 2)
        assert location_path in source_map, f"diagnostic path {location_path} not in supplied sources {list(source_map)}"
        source = source_map[location_path]
        start, length = parse_span(diagnostic["span"])
        assert 0 <= start <= len(source), f"span start {start} outside source length {len(source)}"
        assert length >= 0 and start + length <= len(source), f"span {diagnostic['span']} outside source"
        expected_line = source.count("\n", 0, start) + 1
        line_start = source.rfind("\n", 0, start) + 1
        expected_col = start - line_start + 1
        assert int(location_line) == expected_line, (
            f"{diagnostic['id']} location line {location_line} != {expected_line}"
        )
        assert int(location_col) == expected_col, (
            f"{diagnostic['id']} location column {location_col} != {expected_col}"
        )
        span_text = source[start:start + length]
        if (
            diagnostic["id"] == expected_id
            and expected_token in span_text
            and expected_message in diagnostic["message"]
        ):
            matching.append((diagnostic, span_text))
    assert matching, (
        f"no diagnostic matched id={expected_id} token={expected_token!r} message={expected_message!r}; "
        f"diagnostics={[d['raw'] for d in diagnostics]}"
    )
    print(
        f"OK step07 negative id={expected_id} diagnostics={len(diagnostics)} "
        f"span_text={matching[0][1]!r}"
    )


def main():
    if len(sys.argv) < 2:
        print(
            "usage: verify_step07.py model <main> <math> <output> <private-stdlib> | "
            "bir <bir-dir> <main> | cir <cir-dir> | il <inspect-log> | "
            "negative <output> <id> <token> <message> <source> [source...]",
            file=sys.stderr,
        )
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "model":
        assert len(sys.argv) == 6, "model needs <main> <math> <output> <private-stdlib>"
        check_model(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif mode == "bir":
        assert len(sys.argv) == 4, "bir needs <bir-dir> <main>"
        check_bir(sys.argv[2], sys.argv[3])
    elif mode == "cir":
        assert len(sys.argv) == 3, "cir needs <cir-dir>"
        check_cir(sys.argv[2])
    elif mode == "il":
        assert len(sys.argv) == 3, "il needs <inspect-log>"
        check_il(sys.argv[2])
    elif mode == "negative":
        assert len(sys.argv) >= 7, "negative needs <output> <id> <token> <message> <source> [source...]"
        check_negative(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6:])
    else:
        raise AssertionError(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
