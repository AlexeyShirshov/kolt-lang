#!/usr/bin/env python3
"""Structural assertions for the step-09 cross-module Fib path.

Generic over the producer declaration identity: the fib producer is built by
the gate first, its declaration identity is extracted from the producer model
output, and every consumer-side assertion compares against that identity
verbatim (never a hardcoded identity), separately from the physical CLR
assembly/owner/signature.
"""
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

PRODUCER_ASSEMBLY = "KoltFibLib"
PRODUCER_OWNER = "fibmath.FibKt"
PRODUCER_METHOD = "fib"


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
    assert not by_prefix(entries, "CALL"), "fib app unexpectedly carries an ordinary CLR CALL line"

    imports = by_prefix(entries, "METADATA_IMPORT")
    assert len(imports) == 1, f"expected one METADATA_IMPORT, found {len(imports)}"
    imp = imports[0]
    assert imp["path"] == "fibmath.fib" and imp["simpleName"] == "fib", imp
    assert imp["candidateCount"] == "1", imp
    assert "fibmath.fib" in slice_source(source, imp["span"]), imp

    declarations = by_prefix(entries, "METADATA_FUNCTION")
    assert len(declarations) == 1, f"expected one METADATA_FUNCTION, found {len(declarations)}"
    declaration = declarations[0]
    assert declaration["decl"] == producer_decl, (declaration["decl"], producer_decl)
    assert declaration["logicalName"] == "fibmath.fib", declaration
    assert declaration["logicalSignature"] == "fibmath.fib(n: Int): Int", declaration
    assert declaration["name"] == "fib" and declaration["package"] == "fibmath", declaration
    assert declaration["owner"] == PRODUCER_OWNER and declaration["method"] == "fib", declaration
    assert declaration["assembly"] == PRODUCER_ASSEMBLY and declaration["assemblyVersion"] == "0.0.0.0", declaration
    assert Path(declaration["sourcePath"]) == Path(producer_dll), declaration
    assert declaration["clrSignature"] == "fib(System.Int32): System.Int32", declaration
    assert declaration["returnType"] == "Int", declaration

    calls = by_prefix(entries, "METADATA_CALL")
    assert len(calls) == 1, f"expected one METADATA_CALL line, found {len(calls)}"
    call = calls[0]
    assert call["callee"] == "fib", call
    assert call["decl"] == producer_decl, call
    assert call["logicalName"] == "fibmath.fib", call
    assert call["assembly"] == PRODUCER_ASSEMBLY, call
    assert call["clrOwner"] == PRODUCER_OWNER and call["clrMethod"] == "fib", call
    assert call["clrSignature"] == "fib(System.Int32): System.Int32", call
    assert call["argTypes"] == "Int", call
    assert slice_source(source, call["span"]) == "fib(10)", call
    print(
        f"OK step09 app-model producerDecl={producer_decl} assembly={PRODUCER_ASSEMBLY} "
        f"owner={PRODUCER_OWNER} logicalIdentityDistinctFromClr=True"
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
    return result


def check_bir(bir_path, producer_decl):
    doc = json.loads(Path(bir_path).read_text())
    calls = collect_calls(doc, [])
    cross = [c for c in calls if c.get("method") == "fib"]
    assert len(cross) == 1, f"expected one fib BIR call, found {len(cross)}"
    call = cross[0]
    assert call.get("owner") is None, call
    assert call["declarationId"] == producer_decl, call
    assert call["sig"] == [{"t": "fqn", "name": "kotlin.Int"}], call
    assert call["sty"] == {"t": "fqn", "name": "kotlin.Int"}, call
    assert "nativeMethodKey" not in call, call
    print(f"OK step09 bir producerDecl={producer_decl} nativeMethodKeyAbsent=True")


def check_cir(directory):
    files = sorted(Path(directory).glob("*.cir.json"))
    assert files, f"no CIR files in {directory}"
    cross_calls = []
    for path in files:
        doc = json.loads(path.read_text())
        for method in doc.get("methods", []):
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
                if call.get("method") == "fib":
                    cross_calls.append(call)
    assert len(cross_calls) == 1, f"expected one CIR fib call, found {len(cross_calls)}"
    call = cross_calls[0]
    member = call["memberRef"]
    assert member["assembly"] == PRODUCER_ASSEMBLY, member
    assert member["declaringType"] == {"t": "fqn", "name": PRODUCER_OWNER}, member
    assert member["name"] == "fib", member
    assert member["parameterTypes"] == [{"t": "fqn", "name": "System.Int32"}], member
    assert member["returnType"] == {"t": "fqn", "name": "System.Int32"}, member
    assert "localMethodDefinitionSlot" not in call, "separate-compilation call lowered as local MethodDef"
    print(
        f"OK step09 cir crossRef={PRODUCER_ASSEMBLY}:{PRODUCER_OWNER}.fib(System.Int32) "
        f"localMethodDefinitionSlotAbsent=True"
    )


def check_il(inspect_path):
    text = Path(inspect_path).read_text()
    lines = set(text.splitlines())
    assert f"MEMBERREF parent={PRODUCER_OWNER} name=fib sig=(System.Int32):System.Int32" in lines, text
    assert any(line.startswith(f"REFASM name={PRODUCER_ASSEMBLY} ") for line in lines), text
    assert any(
        line.startswith("CALLTOKEN") and "target=fib" in line
        and "sig=(System.Int32):System.Int32" in line
        for line in lines
    ), text
    assert f"METHOD type={PRODUCER_OWNER}" not in lines, "fib defined locally in consumer assembly"
    print(f"OK step09 il crossRef={PRODUCER_ASSEMBLY}:{PRODUCER_OWNER}.fib(System.Int32)")


def main():
    if len(sys.argv) < 2:
        print(
            "usage: verify_step09.py producer-decl <producer-log> | "
            "app-model <main> <output> <producer-decl> <producer-dll> | "
            "bir <bir-file> <producer-decl> | cir <cir-dir> | il <inspect>",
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
    elif mode == "bir":
        assert len(sys.argv) == 4
        check_bir(sys.argv[2], sys.argv[3])
    elif mode == "cir":
        assert len(sys.argv) == 3
        check_cir(sys.argv[2])
    elif mode == "il":
        assert len(sys.argv) == 3
        check_il(sys.argv[2])
    else:
        raise AssertionError(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
