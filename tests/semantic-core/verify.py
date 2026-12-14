#!/usr/bin/env python3
"""Structural assertions for the semantic-core step-02/step-03 CLI output."""
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')


def fields(line):
    result = {}
    for match in FIELD_RE.finditer(line):
        result[match.group(1)] = match.group(3) if match.group(3) is not None else match.group(4)
    return result


def parse_span(text):
    if text == "-":
        return None
    start, length = text.split(":")
    return int(start), int(length)


def slice_source(source, span):
    if span is None:
        return None
    start, length = span
    assert 0 <= start <= len(source), f"span start {start} outside source length {len(source)}"
    assert length >= 0 and start + length <= len(source), f"span {start}:{length} outside source"
    return source[start:start + length]


def parse_output(text):
    parsed = {
        "model": None,
        "functions": [],
        "diagnostics": [],
        "result": None,
    }
    current = None
    for raw in text.splitlines():
        if not raw.strip():
            continue
        if raw.startswith("MODEL "):
            assert parsed["model"] is None, "duplicate MODEL line"
            parsed["model"] = fields(raw)
        elif raw.startswith("FUNCTION "):
            current = {"line": raw, "params": [], "returns": [], "refs": [], "calls": [], **fields(raw)}
            parsed["functions"].append(current)
        elif raw.startswith("PARAM "):
            assert current is not None, "PARAM without FUNCTION"
            current["params"].append({"line": raw, **fields(raw)})
        elif raw.startswith("RETURN "):
            assert current is not None, "RETURN without FUNCTION"
            current["returns"].append({"line": raw, **fields(raw)})
        elif raw.startswith("REF "):
            assert current is not None, "REF without FUNCTION"
            current["refs"].append({"line": raw, **fields(raw)})
        elif raw.startswith("CALL "):
            assert current is not None, "CALL without FUNCTION"
            current["calls"].append({"line": raw, "args": [], **fields(raw)})
        elif raw.startswith("ARG "):
            assert current is not None, "ARG without FUNCTION"
            assert current["calls"], "ARG without CALL"
            entry = {"line": raw, **fields(raw)}
            matching = [call for call in current["calls"] if call["span"] == entry.get("callSpan")]
            assert matching, f"ARG callSpan {entry.get('callSpan')} has no matching CALL"
            matching[-1]["args"].append(entry)
        elif raw.startswith("DIAGNOSTIC "):
            entry = {"line": raw, **fields(raw)}
            marker = " message="
            entry["message"] = raw.split(marker, 1)[1] if marker in raw else ""
            parsed["diagnostics"].append(entry)
        elif raw.startswith("RESULT "):
            assert parsed["result"] is None, "duplicate RESULT line"
            parsed["result"] = fields(raw)
        else:
            raise AssertionError(f"unexpected output line: {raw}")
    return parsed


def check_positive(fixture_path, output_path):
    source = fixture_path.read_text()
    parsed = parse_output(output_path.read_text())
    assert parsed["result"] == {"bound": "true", "diagnostics": "0"}, parsed["result"]
    assert parsed["diagnostics"] == [], "positive output carries diagnostics"
    assert parsed["model"] is not None, "missing MODEL line"
    assert parsed["model"]["path"] == str(fixture_path), (
        f"model path {parsed['model']['path']} != {fixture_path}"
    )
    assert parsed["functions"], "no FUNCTION lines in positive output"

    all_param_decls = {}
    reference_count = 0
    for function in parsed["functions"]:
        name = function["name"]
        logical_name = function["logicalName"]
        return_type = function["returnType"]
        signature = function["signature"]
        decl = function["decl"]
        assert name and logical_name and decl and signature
        assert slice_source(source, parse_span(function["span"])).lstrip().startswith("fun " + name)
        assert slice_source(source, parse_span(function["nameSpan"])) == name
        assert slice_source(source, parse_span(function["returnTypeSpan"])) == return_type

        expected_signature = logical_name + "(" + ", ".join(
            parameter["name"] + ": " + parameter["type"] for parameter in function["params"]
        ) + "): " + return_type
        assert signature == expected_signature, f"{signature!r} != {expected_signature!r}"

        param_decls = []
        for index, parameter in enumerate(function["params"]):
            assert int(parameter["index"]) == index
            assert parameter["owner"] == decl
            assert slice_source(source, parse_span(parameter["nameSpan"])) == parameter["name"]
            assert slice_source(source, parse_span(parameter["typeSpan"])) == parameter["type"]
            param_span_text = slice_source(source, parse_span(parameter["span"]))
            assert parameter["name"] in param_span_text and parameter["type"] in param_span_text
            assert parameter["decl"] not in [d for _, d in param_decls]
            param_decls.append((parameter["name"], parameter["decl"]))
            all_param_decls.setdefault(parameter["name"], []).append(parameter["decl"])

        for return_entry in function["returns"]:
            assert return_entry["owner"] == decl
            assert "return" in slice_source(source, parse_span(return_entry["span"]))
            value_kind = return_entry["valueKind"]
            if value_kind == "unit":
                assert return_entry["valueSpan"] == "-"
                assert return_entry["valueType"] == "Unit"
                continue
            value_text = slice_source(source, parse_span(return_entry["valueSpan"]))
            if value_kind == "call":
                assert return_entry["valueType"] in ("Int", "Boolean", "Unit")
            else:
                assert return_entry["valueType"] in ("Int", "Boolean")

        for reference in function["refs"]:
            reference_count += 1
            assert reference["owner"] == decl
            assert reference["kind"] == "parameter"
            assert slice_source(source, parse_span(reference["span"])) == reference["name"]
            matches = [d for pname, d in param_decls if pname == reference["name"]]
            assert len(matches) == 1, f"reference {reference['name']} matched {matches}"
            assert reference["decl"] == matches[0], (
                f"reference {reference['name']} resolved to {reference['decl']}, expected {matches[0]}"
            )
            matching_params = [p for p in function["params"] if p["decl"] == reference["decl"]]
            assert len(matching_params) == 1
            assert reference["type"] == matching_params[0]["type"]

        if any(r["valueKind"] == "name" for r in function["returns"]):
            assert len(function["refs"]) == sum(
                1 for r in function["returns"] if r["valueKind"] == "name"
            ), "name return without exactly one REF line"

        validate_calls(function, source)

    for name, decls in all_param_decls.items():
        assert len(decls) == len(set(decls)), f"duplicate declaration identity for parameter {name}: {decls}"

    print(f"OK positive fixture={fixture_path} functions={len(parsed['functions'])} refs={reference_count}")


def validate_calls(function, source):
    params_by_name = {}
    for parameter in function["params"]:
        params_by_name.setdefault(parameter["name"], []).append(parameter)
    call_returns = [
        r for r in function["returns"]
        if r.get("valueKind") == "call"
    ]
    assert len(call_returns) == len(function["calls"]), "call return without exactly one CALL line"
    for index, call in enumerate(function["calls"]):
        assert call["owner"] == function["decl"]
        assert call["callee"]
        assert call["signature"]
        assert call["clrAssembly"]
        assert call["clrAssemblyVersion"]
        assert call["clrOwner"]
        assert call["clrSignature"]
        assert "decl" not in call, "CLR call must not carry a fabricated Kolt declaration identity"
        call_span = parse_span(call["span"])
        call_text = slice_source(source, call_span)
        assert call_text.startswith(call["callee"]), (
            f"call span {call['span']} slice {call_text!r} does not start with {call['callee']!r}"
        )
        matching_return = [
            r for r in call_returns
            if r.get("valueSpan") == call["span"]
        ]
        assert len(matching_return) == 1, (
            f"CALL span {call['span']} does not match exactly one call return valueSpan"
        )
        expected_arg_types = [] if call["argTypes"] == "-" else call["argTypes"].split(",")
        assert len(call["args"]) == len(expected_arg_types), (
            f"CALL {call['callee']} argTypes={call['argTypes']} has {len(call['args'])} ARG lines"
        )
        for arg_index, argument in enumerate(call["args"]):
            assert int(argument["index"]) == arg_index
            assert argument["owner"] == function["decl"]
            assert argument["callSpan"] == call["span"]
            assert argument["type"] == expected_arg_types[arg_index]
            argument_text = slice_source(source, parse_span(argument["span"]))
            kind = argument["kind"]
            if kind == "name":
                assert argument_text == argument["name"]
                matches = params_by_name.get(argument["name"], [])
                assert len(matches) == 1, (
                    f"call argument {argument['name']} matched params {matches}"
                )
                assert argument["decl"] == matches[0]["decl"]
                assert argument["type"] == matches[0]["type"]
            elif kind == "int":
                assert argument_text.replace("_", "") == argument["literal"]
                assert argument["type"] == "Int"
            elif kind == "bool":
                assert argument_text == argument["literal"]
                assert argument["type"] == "Boolean"
            else:
                raise AssertionError(f"unexpected ARG kind {kind}")


def check_positive_clr(
    fixture_path,
    output_path,
    expected_callee,
    expected_signature,
    expected_assembly,
    expected_assembly_version,
    expected_owner,
    expected_clr_signature,
    expected_call_text,
    expected_arg_types,
):
    check_positive(fixture_path, output_path)
    source = fixture_path.read_text()
    parsed = parse_output(output_path.read_text())
    calls = [call for function in parsed["functions"] for call in function["calls"]]
    assert len(calls) == 1, f"expected exactly one CALL line, found {len(calls)}"
    call = calls[0]
    assert call["callee"] == expected_callee
    assert call["signature"] == expected_signature
    assert call["clrAssembly"] == expected_assembly
    assert call["clrAssemblyVersion"] == expected_assembly_version
    assert call["clrOwner"] == expected_owner
    assert call["clrSignature"] == expected_clr_signature
    assert call["argTypes"] == expected_arg_types
    assert slice_source(source, parse_span(call["span"])) == expected_call_text
    print(
        f"OK positive-clr fixture={fixture_path} callee={expected_callee} "
        f"assembly={expected_assembly} owner={expected_owner} signature={expected_clr_signature}"
    )


def check_negative(fixture_path, output_path, expected_id, expected_token, expected_message):
    source = fixture_path.read_text()
    raw_text = output_path.read_text()
    parsed = parse_output(raw_text)
    assert parsed["result"] is not None, "missing RESULT line"
    assert parsed["result"]["bound"] == "false", parsed["result"]
    diagnostics = parsed["diagnostics"]
    assert diagnostics, "negative output has no DIAGNOSTIC lines"
    assert parsed["result"]["diagnostics"] == str(len(diagnostics)), (
        f"RESULT says {parsed['result']['diagnostics']} diagnostics, found {len(diagnostics)}"
    )
    assert parsed["model"] is None, "negative output must not contain a MODEL line"
    assert parsed["functions"] == [], "negative output must not present bound functions"
    assert "RESULT bound=false" in raw_text

    lines = source.splitlines()
    matching = []
    for diagnostic in diagnostics:
        start, length = parse_span(diagnostic["span"])
        assert 0 <= start <= len(source)
        assert length >= 0 and start + length <= len(source)
        location_path, location_line, location_col = diagnostic["location"].rsplit(":", 2)
        assert location_path == str(fixture_path)
        expected_line = source.count("\n", 0, start) + 1
        line_start = source.rfind("\n", 0, start) + 1
        expected_col = start - line_start + 1
        assert int(location_line) == expected_line, (
            f"diagnostic location line {location_line} != {expected_line}"
        )
        assert int(location_col) == expected_col, (
            f"diagnostic location column {location_col} != {expected_col}"
        )
        span_text = source[start:start + length]
        if diagnostic["id"] == expected_id and expected_token in span_text and expected_message in diagnostic["message"]:
            matching.append((diagnostic, span_text))
    assert matching, (
        f"no diagnostic matched id={expected_id} token={expected_token!r} "
        f"message substring={expected_message!r}; output:\n{raw_text}"
    )
    print(
        f"OK negative fixture={fixture_path} id={expected_id} diagnostics={len(diagnostics)} "
        f"span_text={matching[0][1]!r}"
    )


def main():
    if len(sys.argv) < 4:
        print(
            "usage: verify.py positive <fixture> <output> | "
            "positive-clr <fixture> <output> <callee> <logical-signature> <clr-assembly> "
            "<clr-assembly-version> <clr-owner> <clr-signature> <call-text> <arg-types> | "
            "negative <fixture> <output> <id> <token> <message-substring>",
            file=sys.stderr,
        )
        sys.exit(2)
    mode = sys.argv[1]
    fixture_path = Path(sys.argv[2])
    output_path = Path(sys.argv[3])
    if mode == "positive":
        check_positive(fixture_path, output_path)
    elif mode == "positive-clr":
        if len(sys.argv) < 12:
            print(
                "positive-clr mode needs <callee> <logical-signature> <clr-assembly> "
                "<clr-assembly-version> <clr-owner> <clr-signature> <call-text> <arg-types>",
                file=sys.stderr,
            )
            sys.exit(2)
        check_positive_clr(
            fixture_path,
            output_path,
            sys.argv[4],
            sys.argv[5],
            sys.argv[6],
            sys.argv[7],
            sys.argv[8],
            sys.argv[9],
            sys.argv[10],
            sys.argv[11],
        )
    elif mode == "negative":
        if len(sys.argv) < 7:
            print("negative mode needs <id> <token> <message-substring>", file=sys.stderr)
            sys.exit(2)
        check_negative(fixture_path, output_path, sys.argv[4], sys.argv[5], sys.argv[6])
    else:
        raise AssertionError(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
