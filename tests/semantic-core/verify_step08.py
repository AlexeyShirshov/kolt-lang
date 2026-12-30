#!/usr/bin/env python3
"""Structural assertions for the step-08 separate-compilation Kolt library path."""
import json
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')

MODEL_PREFIXES = {
    "MODEL", "STDLIB", "STDLIB_FUNCTION", "STDLIB_IMPORT", "STDLIB_CALL", "STDLIB_ARG",
    "SOURCE_IMPORT", "METADATA_IMPORT", "METADATA_FUNCTION", "METADATA_CALL", "METADATA_ARG",
    "FUNCTION", "PARAM", "LOCAL", "WHILE", "IF", "RETURN", "REF", "BINARY",
    "ASSIGN", "ARRAY_SET", "ARRAY_GET", "ARRAY_LEN", "ARRAY_NEW",
    "EXPR_STMT", "KOTLIN_CALL", "CALL", "ARG", "RESULT", "DIAGNOSTIC",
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
        assert prefix in MODEL_PREFIXES, f"unexpected output line: {raw}"
        entry = {"prefix": prefix, "raw": raw}
        entry.update(fields(raw))
        if prefix == "DIAGNOSTIC":
            marker = " message="
            entry["message"] = raw.split(marker, 1)[1] if marker in raw else ""
        entries.append(entry)
    return entries


def by_prefix(entries, prefix):
    return [entry for entry in entries if entry["prefix"] == prefix]


def check_producer_decl(output_path):
    entries = parse_output(Path(output_path).read_text())
    functions = by_prefix(entries, "FUNCTION")
    assert len(functions) == 1, f"expected one producer FUNCTION, found {len(functions)}"
    print(functions[0]["decl"])


def check_app_model(main_path, output_path, producer_decl, producer_dll):
    main_path = Path(main_path)
    source = main_path.read_text()
    entries = parse_output(Path(output_path).read_text())
    assert not any(entry["prefix"] == "DIAGNOSTIC" for entry in entries), "positive output carries diagnostics"
    results = by_prefix(entries, "RESULT")
    assert len(results) == 1 and results[0]["bound"] == "true" and results[0]["diagnostics"] == "0", results
    models = by_prefix(entries, "MODEL")
    assert len(models) == 1 and models[0]["path"] == str(main_path), models
    assert not by_prefix(entries, "SOURCE_IMPORT"), "producer source import leaked into separate compilation"
    assert not by_prefix(entries, "KOTLIN_CALL"), "producer call bound as same-compilation source call"

    imports = by_prefix(entries, "METADATA_IMPORT")
    assert len(imports) == 1, f"expected one METADATA_IMPORT, found {len(imports)}"
    imp = imports[0]
    assert imp["path"] == "math.sumSquares" and imp["simpleName"] == "sumSquares", imp
    assert imp["candidateCount"] == "1", imp
    assert "math.sumSquares" in slice_source(source, imp["span"]), imp

    declarations = by_prefix(entries, "METADATA_FUNCTION")
    assert len(declarations) == 1, f"expected one METADATA_FUNCTION, found {len(declarations)}"
    declaration = declarations[0]
    assert declaration["decl"] == producer_decl, (declaration["decl"], producer_decl)
    assert declaration["logicalName"] == "math.sumSquares", declaration
    assert declaration["logicalSignature"] == "math.sumSquares(n: Int): Int", declaration
    assert declaration["name"] == "sumSquares" and declaration["package"] == "math", declaration
    assert declaration["owner"] == "math.MathKt" and declaration["method"] == "sumSquares", declaration
    assert declaration["assembly"] == "KoltMathLib" and declaration["assemblyVersion"] == "0.0.0.0", declaration
    assert Path(declaration["sourcePath"]) == Path(producer_dll), declaration
    assert declaration["clrSignature"] == "sumSquares(System.Int32): System.Int32", declaration
    assert declaration["returnType"] == "Int", declaration

    calls = by_prefix(entries, "METADATA_CALL")
    assert len(calls) == 2, f"expected two METADATA_CALL lines, found {len(calls)}"
    expected_spans = {"sumSquares(10)", "sumSquares(n)"}
    seen_spans = set()
    for call in calls:
        assert call["callee"] == "sumSquares", call
        assert call["decl"] == producer_decl, call
        assert call["logicalName"] == "math.sumSquares", call
        assert call["assembly"] == "KoltMathLib", call
        assert call["clrOwner"] == "math.MathKt" and call["clrMethod"] == "sumSquares", call
        assert call["clrSignature"] == "sumSquares(System.Int32): System.Int32", call
        assert call["argTypes"] == "Int", call
        seen_spans.add(slice_source(source, call["span"]))
    assert seen_spans == expected_spans, seen_spans

    clr_calls = by_prefix(entries, "CALL")
    assert len(clr_calls) == 1, f"expected one CLR CALL line, found {len(clr_calls)}"
    add = clr_calls[0]
    assert add["callee"] == "Add", add
    assert add["clrAssembly"] == "TargetLibrary" and add["clrAssemblyVersion"] == "1.0.0.0", add
    assert add["clrOwner"] == "TargetLib.MathOps", add
    assert add["clrSignature"] == "Add(System.Int32, System.Int32): System.Int32", add
    assert "decl" not in add, "ordinary CLR member gained a fabricated Kolt declaration identity"
    assert slice_source(source, add["span"]) == "Add(20, 22)", add
    print(
        f"OK step08 app-model producerDecl={producer_decl} assembly=KoltMathLib "
        f"clrAdd=TargetLibrary:TargetLib.MathOps.Add(System.Int32,System.Int32)"
    )


def check_bool_model(source_path, output_path, bool_decl):
    source = Path(source_path).read_text()
    entries = parse_output(Path(output_path).read_text())
    assert not any(entry["prefix"] == "DIAGNOSTIC" for entry in entries), "positive output carries diagnostics"
    imports = by_prefix(entries, "METADATA_IMPORT")
    assert len(imports) == 1 and imports[0]["candidateCount"] == "2", imports
    declarations = by_prefix(entries, "METADATA_FUNCTION")
    assert len(declarations) == 1 and declarations[0]["decl"] == bool_decl, declarations
    assert declarations[0]["assembly"] == "KoltMathBoolLib", declarations
    assert declarations[0]["clrSignature"] == "sumSquares(System.Boolean): System.Int32", declarations
    calls = by_prefix(entries, "METADATA_CALL")
    assert len(calls) == 1 and calls[0]["decl"] == bool_decl, calls
    assert calls[0]["argTypes"] == "Boolean", calls
    assert slice_source(source, calls[0]["span"]) == "sumSquares(flag)", calls
    print(f"OK step08 bool-model decl={bool_decl} signatureDiscrimination=Boolean")


def collect_calls(node, result):
    if isinstance(node, dict):
        if node.get("k") == "callStatic":
            result.append(node)
        for value in node.values():
            collect_calls(value, result)
    elif isinstance(node, list):
        for value in node:
            collect_calls(value, result)
    return result


def check_bir(bir_path, producer_decl):
    doc = json.loads(Path(bir_path).read_text())
    calls = collect_calls(doc, [])
    cross = [c for c in calls if c.get("method") == "sumSquares"]
    assert len(cross) == 2, f"expected two sumSquares BIR calls, found {len(cross)}"
    for call in cross:
        assert call.get("owner") is None, call
        assert call["declarationId"] == producer_decl, call
        assert call["sig"] == [{"t": "fqn", "name": "kotlin.Int"}], call
        assert call["sty"] == {"t": "fqn", "name": "kotlin.Int"}, call
        assert "nativeMethodKey" not in call, call
    add_calls = [c for c in calls if c.get("method") == "Add"]
    assert len(add_calls) == 1, f"expected one Add BIR call, found {len(add_calls)}"
    add = add_calls[0]
    assert "declarationId" not in add, "ordinary CLR Add call gained a declarationId"
    assert add["nativeMethodKey"], add
    assert add["ownerType"]["name"] == "TargetLib.MathOps", add
    assert add["ownerType"]["assembly"] == "TargetLibrary", add
    print(f"OK step08 bir producerDecl={producer_decl} addNativeKeyPresent=True addDeclarationIdAbsent=True")


def check_cir(directory, producer_assembly, producer_owner):
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    cross_calls = []
    add_calls = []
    for path in files:
        doc = json.loads(path.read_text())
        for method in doc.get("methods", []):
            calls = []
            collect_calls(method.get("body", []), calls)
            # Ordinary CLR calls lower to CIR k=clrStatic (selected by nativeMethodKey);
            # Kolt metadata calls lower to k=callStatic (selected by declarationId).
            all_nodes = []

            def collect_all(node):
                if isinstance(node, dict):
                    if node.get("k") in ("callStatic", "clrStatic"):
                        all_nodes.append(node)
                    for value in node.values():
                        collect_all(value)
                elif isinstance(node, list):
                    for value in node:
                        collect_all(value)

            collect_all(method.get("body", []))
            for call in all_nodes:
                if call.get("method") == "sumSquares":
                    cross_calls.append(call)
                if call.get("method") == "Add":
                    add_calls.append(call)
    assert len(cross_calls) == 2, f"expected two CIR sumSquares calls, found {len(cross_calls)}"
    for call in cross_calls:
        member = call["memberRef"]
        assert member["assembly"] == producer_assembly, member
        assert member["declaringType"] == {"t": "fqn", "name": producer_owner}, member
        assert member["name"] == "sumSquares", member
        assert member["parameterTypes"] == [{"t": "fqn", "name": "System.Int32"}], member
        assert member["returnType"] == {"t": "fqn", "name": "System.Int32"}, member
        assert "localMethodDefinitionSlot" not in call, "separate-compilation call lowered as local MethodDef"
    assert len(add_calls) == 1, f"expected one CIR Add call, found {len(add_calls)}"
    assert add_calls[0]["k"] == "clrStatic", add_calls[0]
    member = add_calls[0]["memberRef"]
    assert member["assembly"] == "TargetLibrary", member
    assert member["declaringType"] == {"t": "fqn", "name": "TargetLib.MathOps"}, member
    assert member["name"] == "Add", member
    print(
        f"OK step08 cir crossRef={producer_assembly}:{producer_owner}.sumSquares(System.Int32) "
        f"addRef=TargetLibrary:TargetLib.MathOps.Add"
    )


def check_cir_bool(directory):
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    calls = []
    for path in files:
        doc = json.loads(path.read_text())
        for method in doc.get("methods", []):
            calls.extend(collect_calls(method.get("body", []), []))
    cross = [c for c in calls if c.get("method") == "sumSquares"]
    assert len(cross) == 1, f"expected one CIR sumSquares call, found {len(cross)}"
    member = cross[0]["memberRef"]
    assert member["assembly"] == "KoltMathBoolLib", member
    assert member["declaringType"] == {"t": "fqn", "name": "math.MathboolKt"}, member
    assert member["parameterTypes"] == [{"t": "fqn", "name": "System.Boolean"}], member
    assert member["returnType"] == {"t": "fqn", "name": "System.Int32"}, member
    assert "localMethodDefinitionSlot" not in cross[0], "bool call lowered as local MethodDef"
    print("OK step08 bool-cir crossRef=KoltMathBoolLib:math.MathboolKt.sumSquares(System.Boolean)")


def check_il(inspect_path, producer_assembly, producer_owner):
    text = Path(inspect_path).read_text()
    lines = set(text.splitlines())
    assert f"MEMBERREF parent={producer_owner} name=sumSquares sig=(System.Int32):System.Int32" in lines, text
    assert any(line.startswith(f"REFASM name={producer_assembly} ") for line in lines), text
    assert "MEMBERREF parent=TargetLib.MathOps name=Add sig=(System.Int32,System.Int32):System.Int32" in lines, text
    assert any(
        "target=TargetLib.MathOps.Add" in line and "sig=(System.Int32,System.Int32):System.Int32" in line
        for line in lines
    ), text
    print(f"OK step08 il crossRef={producer_assembly}:{producer_owner}.sumSquares addRef=TargetLibrary")


def check_il_bool(inspect_path):
    text = Path(inspect_path).read_text()
    lines = set(text.splitlines())
    assert "MEMBERREF parent=math.MathboolKt name=sumSquares sig=(System.Boolean):System.Int32" in lines, text
    assert any(line.startswith("REFASM name=KoltMathBoolLib ") for line in lines), text
    print("OK step08 bool-il crossRef=KoltMathBoolLib:math.MathboolKt.sumSquares(System.Boolean)")


def check_negative(output_path, expected_id, expected_token, expected_message, source_paths):
    source_map = {str(Path(path)): Path(path).read_text() for path in source_paths}
    raw = Path(output_path).read_text()
    entries = parse_output(raw)
    diagnostics = [entry for entry in entries if entry["prefix"] == "DIAGNOSTIC"]
    results = by_prefix(entries, "RESULT")
    assert len(results) == 1 and results[0]["bound"] == "false", results
    assert results[0]["diagnostics"] == str(len(diagnostics))
    assert not any(
        entry["prefix"] in ("MODEL", "FUNCTION", "METADATA_FUNCTION", "METADATA_CALL") for entry in entries
    ), "negative output carries a bound model"
    assert diagnostics, "negative output has no DIAGNOSTIC lines"
    matching = []
    for diagnostic in diagnostics:
        location_path, location_line, location_col = diagnostic["location"].rsplit(":", 2)
        assert location_path in source_map, f"diagnostic path {location_path} not in supplied sources"
        source = source_map[location_path]
        start, length = parse_span(diagnostic["span"])
        assert 0 <= start <= len(source), f"span start {start} outside source length {len(source)}"
        assert length >= 0 and start + length <= len(source), f"span {diagnostic['span']} outside source"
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
    print(f"OK step08 negative id={expected_id} diagnostics={len(diagnostics)} span_text={matching[0][1]!r}")


def main():
    if len(sys.argv) < 2:
        print(
            "usage: verify_step08.py producer-decl <producer-log> | "
            "app-model <main> <output> <producer-decl> <producer-dll> | "
            "bool-model <source> <output> <bool-decl> | "
            "bir <bir-file> <producer-decl> | cir <cir-dir> <assembly> <owner> | cir-bool <cir-dir> | "
            "il <inspect> <assembly> <owner> | il-bool <inspect> | "
            "negative <output> <id> <token> <message> <source> [source...]",
            file=sys.stderr,
        )
        sys.exit(2)
    mode = sys.argv[1]
    if mode == "producer-decl":
        assert len(sys.argv) == 3
        check_producer_decl(sys.argv[2])
    elif mode == "app-model":
        assert len(sys.argv) == 6
        check_app_model(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif mode == "bool-model":
        assert len(sys.argv) == 5
        check_bool_model(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == "bir":
        assert len(sys.argv) == 4
        check_bir(sys.argv[2], sys.argv[3])
    elif mode == "cir":
        assert len(sys.argv) == 5
        check_cir(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == "cir-bool":
        assert len(sys.argv) == 3
        check_cir_bool(sys.argv[2])
    elif mode == "il":
        assert len(sys.argv) == 5
        check_il(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == "il-bool":
        assert len(sys.argv) == 3
        check_il_bool(sys.argv[2])
    elif mode == "negative":
        assert len(sys.argv) >= 7
        check_negative(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6:])
    else:
        raise AssertionError(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
