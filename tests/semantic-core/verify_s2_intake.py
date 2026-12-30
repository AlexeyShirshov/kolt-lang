#!/usr/bin/env python3
"""Focused assertions for issue-93 Step S2: explicit in-process #61 handoff + isolation."""
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')


def fields(line):
    result = {}
    for match in FIELD_RE.finditer(line):
        result[match.group(1)] = match.group(3) if match.group(3) is not None else match.group(4)
    return result


def load_case(work, name):
    case = work / name
    lines = (case / "out.log").read_text().splitlines()
    rc = int((case / "rc").read_text().strip())
    cwd_entries = sorted(p.name for p in (case / "cwd").iterdir())
    return rc, lines, cwd_entries


def find_prefix(lines, prefix):
    found = [line for line in lines if line.startswith(prefix)]
    return found


def one_prefix(lines, prefix):
    found = find_prefix(lines, prefix)
    assert len(found) == 1, f"expected exactly one {prefix!r} line, found {len(found)}"
    return found[0]


def assert_no_default_route(lines):
    for prefix in ("MODEL ", "FUNCTION ", "PARAM ", "IF ", "KOTLIN_CALL "):
        assert not find_prefix(lines, prefix), f"default model output line leaked on experimental route: {prefix}"


def parse_default_model(lines, fib):
    assert lines[-1] == "RESULT bound=true diagnostics=0", lines[-1]
    for prefix in ("SELECTION ", "PROVENANCE ", "EXPERIMENTAL_", "OUTCOME "):
        assert not find_prefix(lines, prefix), f"experimental route output leaked on default run: {prefix}"
    model_line = one_prefix(lines, "MODEL ")
    assert fields(model_line)["path"] == fib and fields(model_line)["package"] == "-"
    function_line = one_prefix(lines, "FUNCTION ")
    function = fields(function_line)
    expected_decl = "kolt-source-v1:" + fib + "#fib@0:99"
    expected_param_decl = expected_decl + "/param/0@8:1"
    assert function["name"] == "fib" and function["logicalName"] == "fib"
    assert function["signature"] == "fib(n: Int): Int"
    assert function["returnType"] == "Int"
    assert function["flowCanCompleteNormally"] == "false"
    assert function["decl"] == expected_decl, function["decl"]
    param_line = one_prefix(lines, "PARAM ")
    param = fields(param_line)
    assert param["owner"] == expected_decl and param["index"] == "0"
    assert param["name"] == "n" and param["type"] == "Int"
    assert param["decl"] == expected_param_decl, param["decl"]
    if_line = one_prefix(lines, "IF ")
    if_fields = fields(if_line)
    assert if_fields["owner"] == expected_decl
    assert if_fields["conditionType"] == "Boolean"
    assert if_fields["hasElse"] == "false"
    assert if_fields["thenCanCompleteNormally"] == "false"
    assert if_fields["elseCanCompleteNormally"] == "-"
    calls = find_prefix(lines, "KOTLIN_CALL ")
    assert len(calls) == 2, f"expected two recursive calls, found {len(calls)}"
    for call_line in calls:
        call = fields(call_line)
        assert call["owner"] == expected_decl
        assert call["callee"] == "fib"
        assert call["decl"] == expected_decl
        assert call["signature"] == "fib(n: Int): Int"
        assert call["argTypes"] == "Int"
    return {
        "function_decl": expected_decl,
        "param_decl": expected_param_decl,
        "signature": "fib(n: Int): Int",
        "returnType": "Int",
        "flowCanCompleteNormally": "false",
        "call_decls": [expected_decl, expected_decl],
    }


def check_experimental_fib(work, case_name, fib, expected_facts):
    rc, lines, cwd_entries = load_case(work, case_name)
    assert rc == 0, f"{case_name}: expected exit 0, got {rc}"
    assert cwd_entries == [], f"{case_name}: experimental route wrote files in cwd: {cwd_entries}"
    assert_no_default_route(lines)
    assert one_prefix(lines, "SELECTION ") == "SELECTION route=experimental-intake explicit=true"
    assert fields(one_prefix(lines, "SELECTION "))["route"] == "experimental-intake"
    producer = fields(one_prefix(lines, "PROVENANCE producer=Kolt.Semantic.analyzeSources "))
    consumer = fields(one_prefix(lines, "EXPERIMENTAL_CONSUMER "))
    handoff = fields(one_prefix(lines, "EXPERIMENTAL_HANDOFF "))
    assert producer["producer"] == "Kolt.Semantic.analyzeSources"
    assert producer["files"] == "1"
    assert consumer["process"] == producer["process"]
    assert consumer["route"] == "experimental-intake"
    assert consumer["compilationObject"] == producer["compilationObject"]
    assert consumer["files"] == "1"
    assert handoff["process"] == producer["process"]
    assert handoff["route"] == "experimental-intake"
    assert handoff["compilationObject"] == producer["compilationObject"]
    assert handoff["source"] == fib
    assert handoff["package"] == "-"
    assert handoff["functions"] == "1"
    assert int(producer["process"]) > 0
    function_line = one_prefix(lines, "EXPERIMENTAL_FUNCTION ")
    function = fields(function_line)
    assert function["owner"] == expected_facts["function_decl"]
    assert function["name"] == "fib" and function["logicalName"] == "fib"
    assert function["signature"] == expected_facts["signature"]
    assert function["returnType"] == expected_facts["returnType"]
    assert function["flowCanCompleteNormally"] == expected_facts["flowCanCompleteNormally"]
    assert function["blockCanCompleteNormally"] == expected_facts["flowCanCompleteNormally"]
    param = fields(one_prefix(lines, "EXPERIMENTAL_PARAM "))
    assert param["owner"] == expected_facts["function_decl"]
    assert param["index"] == "0" and param["name"] == "n" and param["type"] == "Int"
    assert param["decl"] == expected_facts["param_decl"]
    selected_calls = find_prefix(lines, "EXPERIMENTAL_SELECTED_CALL ")
    assert len(selected_calls) == 2, f"{case_name}: expected 2 selected calls, found {len(selected_calls)}"
    call_decls = []
    for line in selected_calls:
        call = fields(line)
        assert call["kind"] == "kotlin_call"
        assert call["owner"] == expected_facts["function_decl"]
        assert call["callee"] == "fib"
        assert call["signature"] == expected_facts["signature"]
        assert call["returnType"] == expected_facts["returnType"]
        assert call["argCount"] == "1"
        call_decls.append(call["decl"])
    assert call_decls == expected_facts["call_decls"], call_decls
    flow_lines = find_prefix(lines, "EXPERIMENTAL_FLOW ")
    assert len(flow_lines) == 1, flow_lines
    flow = fields(flow_lines[0])
    assert flow["kind"] == "if"
    assert flow["owner"] == expected_facts["function_decl"]
    assert flow["conditionType"] == "Boolean"
    assert flow["hasElse"] == "false"
    assert flow["thenCanCompleteNormally"] == "false"
    assert flow["elseCanCompleteNormally"] == "-"
    name_refs = find_prefix(lines, "EXPERIMENTAL_FACT kind=name_ref ")
    assert len(name_refs) == 4, f"{case_name}: expected 4 name references, found {len(name_refs)}"
    for line in name_refs:
        ref = fields(line)
        assert ref["name"] == "n" and ref["type"] == "Int" and ref["decl"] == expected_facts["param_decl"]
        assert ref["parameter"] == "true"
    binary_facts = find_prefix(lines, "EXPERIMENTAL_FACT kind=binary ")
    assert len(binary_facts) == 4, f"{case_name}: expected 4 binary facts, found {len(binary_facts)}"
    summary = fields(one_prefix(lines, "EXPERIMENTAL_SUMMARY "))
    assert summary["route"] == "experimental-intake"
    assert summary["consumed"] == "true"
    assert summary["process"] == producer["process"]
    assert summary["compilationObject"] == producer["compilationObject"]
    assert summary["source"] == fib
    assert summary["functions"] == "1"
    assert summary["params"] == "1"
    assert summary["statements"] == "3"
    assert summary["expressions"] == "13"
    assert summary["selectedCalls"] == "2"
    assert summary["flowFacts"] == "2"
    assert int(summary["typeFacts"]) >= 15
    assert int(summary["identityFacts"]) >= 9
    assert one_prefix(lines, "OUTCOME ") == "OUTCOME route=experimental-intake outcome=consumed errors=0"
    assert one_prefix(lines, "RESULT ") == "RESULT route=experimental-intake bound=true consumed=true diagnostics=0"
    return producer["process"], producer["compilationObject"]


def check_unsupported(work, add):
    case = work / "experimental-unsupported"
    rc, lines, cwd_entries = load_case(work, "experimental-unsupported")
    assert rc == 1, f"expected explicit failure exit 1, got {rc}"
    assert cwd_entries == [], f"unsupported experimental run wrote files in cwd: {cwd_entries}"
    assert_no_default_route(lines)
    assert find_prefix(lines, "SELECTION ") == ["SELECTION route=experimental-intake explicit=true"]
    producer = fields(one_prefix(lines, "PROVENANCE producer=Kolt.Semantic.analyzeSources "))
    consumer = fields(one_prefix(lines, "EXPERIMENTAL_CONSUMER "))
    handoff = fields(one_prefix(lines, "EXPERIMENTAL_HANDOFF "))
    assert consumer["process"] == producer["process"]
    assert consumer["compilationObject"] == producer["compilationObject"]
    assert handoff["source"] == add
    unsupported = find_prefix(lines, "EXPERIMENTAL_UNSUPPORTED ")
    assert len(unsupported) == 1, f"expected one explicit unsupported line, found {len(unsupported)}"
    parsed = fields(unsupported[0])
    assert parsed["kind"] == "clr_call", parsed
    assert parsed["span"] == "79:16", parsed
    assert "CLR calls are outside" in unsupported[0]
    assert one_prefix(lines, "OUTCOME ") == "OUTCOME route=experimental-intake outcome=explicit-failure errors=1"
    assert one_prefix(lines, "RESULT ") == "RESULT route=experimental-intake bound=true consumed=false experimental_errors=1"
    assert not find_prefix(lines, "EXPERIMENTAL_SUMMARY ")
    assert not (case / "should-not-exist.bir.json").exists()
    assert not list(case.rglob("*.bir.json"))
    assert not list(case.rglob("*.cir.json"))
    assert not list(case.rglob("*.dll"))


def check_incompatible(work):
    case = work / "experimental-incompatible"
    rc, lines, cwd_entries = load_case(work, "experimental-incompatible")
    assert rc == 2, f"expected explicit usage failure exit 2, got {rc}"
    assert cwd_entries == [], cwd_entries
    joined = "\n".join(lines)
    assert "--experimental-intake cannot be combined with --emit-bir or --emit-bir-dir" in joined
    for prefix in ("SELECTION ", "PROVENANCE ", "EXPERIMENTAL_", "OUTCOME "):
        assert not find_prefix(lines, prefix), f"incompatible selection entered route: {prefix}"
    assert not (case / "should-not-exist.bir.json").exists()
    assert not list(case.rglob("*.bir.json"))
    assert not list(case.rglob("*.cir.json"))
    assert not list(case.rglob("*.dll"))


def check_incomplete(work):
    rc, lines, cwd_entries = load_case(work, "experimental-incomplete")
    assert rc == 1, f"expected binding failure exit 1, got {rc}"
    assert cwd_entries == [], cwd_entries
    assert find_prefix(lines, "SELECTION ") == ["SELECTION route=experimental-intake explicit=true"]
    assert find_prefix(lines, "DIAGNOSTIC id=KSE0004 "), "missing KSE0004 diagnostic"
    assert "RESULT bound=false diagnostics=1" in lines
    assert_no_default_route(lines)
    assert not find_prefix(lines, "EXPERIMENTAL_CONSUMER ")
    assert not find_prefix(lines, "EXPERIMENTAL_HANDOFF ")
    assert not find_prefix(lines, "EXPERIMENTAL_SUMMARY ")


def main():
    if len(sys.argv) != 6:
        print("usage: verify_s2_intake.py <work> <fib.kolt> <add.kolt> <missing-return.kolt> <compile-refs.txt>", file=sys.stderr)
        sys.exit(2)
    work = Path(sys.argv[1])
    fib = sys.argv[2]
    add = sys.argv[3]
    negative = sys.argv[4]
    refs = Path(sys.argv[5])
    assert refs.is_file() and refs.stat().st_size > 0, f"missing compile refs: {refs}"
    refs_lines = [line for line in refs.read_text().splitlines() if line]
    assert len(refs_lines) == 170, f"expected 170 MSBuild-selected compile refs, found {len(refs_lines)}"

    # Default (selection off) retains the #61 model path.
    rc, lines, cwd_entries = load_case(work, "default-model")
    assert rc == 0, f"default model run exit {rc}"
    assert cwd_entries == [], cwd_entries
    default_facts = parse_default_model(lines, fib)

    # Default --emit-bir still works with no experimental selection.
    rc, lines, cwd_entries = load_case(work, "default-bir")
    assert rc == 0, f"default emit-bir run exit {rc}"
    assert cwd_entries == [], cwd_entries
    parse_default_model(lines, fib)
    bir = work / "default-bir" / "fib.bir.json"
    assert bir.is_file() and bir.stat().st_size > 0, "default --emit-bir did not write BIR"
    bir_text = bir.read_text()
    assert '"fileClass":"FibKt"' in bir_text
    assert '"name":"fib"' in bir_text

    # Experimental selection: authentic in-process handoff facts for Fib.
    p1, h1 = check_experimental_fib(work, "experimental-fib", fib, default_facts)
    p2, h2 = check_experimental_fib(work, "experimental-fib-repeat", fib, default_facts)
    assert p1 != p2, f"repeat run reused process id {p1} (transient provenance expected)"

    check_unsupported(work, add)
    check_incompatible(work)
    check_incomplete(work)

    tripwire = work / "tripwire.log"
    assert tripwire.is_file() and tripwire.read_text() == "", "legacy/foreign tool tripwire was not clean"

    print(
        "S2_INTAKE_OK cases=7 default_model_facts_match=true experimental_processes="
        + p1 + "," + p2 + " tripwire=clean no_bir_cir_on_experimental=true unsupported_explicit_fail=true"
    )
    print("NOTE negative fixture:", Path(negative).name, "used for incomplete binding failure case")


if __name__ == "__main__":
    main()
