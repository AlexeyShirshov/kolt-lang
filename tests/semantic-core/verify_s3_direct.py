#!/usr/bin/env python3
"""Focused assertions for issue-93 Step S3: direct in-process CIL/PE emission slice."""
import hashlib
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z0-9_]+)=("([^"]*)"|(\S+))')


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
    out_entries = sorted(p.name for p in (case / "out").iterdir())
    return rc, lines, cwd_entries, out_entries, case


def find_prefix(lines, prefix):
    return [line for line in lines if line.startswith(prefix)]


def one_prefix(lines, prefix):
    found = find_prefix(lines, prefix)
    assert len(found) == 1, f"expected exactly one {prefix!r} line, found {len(found)}: {found}"
    return found[0]


def assert_no_default_route(lines):
    for prefix in ("MODEL ", "FUNCTION ", "PARAM ", "IF ", "KOTLIN_CALL ", "RETURN "):
        assert not find_prefix(lines, prefix), f"default model output leaked on experimental route: {prefix}"


def assert_no_experimental_route(lines):
    for prefix in ("SELECTION ", "PROVENANCE ", "EXPERIMENTAL_", "DIRECT_", "OUTCOME "):
        assert not find_prefix(lines, prefix), f"experimental route output leaked on default run: {prefix}"


def assert_no_bir_cir(case):
    assert not list(case.rglob("*.bir.json")), list(case.rglob("*.bir.json"))
    assert not list(case.rglob("*.cir.json")), list(case.rglob("*.cir.json"))


def parse_default_model(lines, fib):
    assert lines[-1] == "RESULT bound=true diagnostics=0", lines[-1]
    assert_no_experimental_route(lines)
    model_line = one_prefix(lines, "MODEL ")
    assert fields(model_line)["path"] == fib and fields(model_line)["package"] == "-"
    function = fields(one_prefix(lines, "FUNCTION "))
    expected_decl = "kolt-source-v1:" + fib + "#fib@0:99"
    expected_param_decl = expected_decl + "/param/0@8:1"
    assert function["name"] == "fib" and function["signature"] == "fib(n: Int): Int"
    assert function["decl"] == expected_decl and function["flowCanCompleteNormally"] == "false"
    parameter = fields(one_prefix(lines, "PARAM "))
    assert parameter["owner"] == expected_decl and parameter["decl"] == expected_param_decl
    assert parameter["name"] == "n" and parameter["type"] == "Int"
    assert len(find_prefix(lines, "KOTLIN_CALL ")) == 2
    return expected_decl


def check_direct_fib(work, case_name, fib, expected_decl):
    rc, lines, cwd_entries, out_entries, case = load_case(work, case_name)
    assert rc == 0, f"{case_name}: expected exit 0, got {rc}"
    assert cwd_entries == [], f"{case_name}: direct route wrote files in cwd: {cwd_entries}"
    assert_no_default_route(lines)
    selection = fields(one_prefix(lines, "SELECTION "))
    assert selection["route"] == "experimental-direct-pe"
    assert selection["explicit"] == "true"
    expected_output = str(case / "out" / "FibProgram.dll")
    assert selection["output"] == expected_output
    producer = fields(one_prefix(lines, "PROVENANCE "))
    consumer = fields(one_prefix(lines, "DIRECT_CONSUMER "))
    assert producer["producer"] == "Kolt.Semantic.analyzeSources"
    assert producer["files"] == "1"
    assert consumer["process"] == producer["process"]
    assert consumer["route"] == "experimental-direct-pe"
    assert consumer["compilationObject"] == producer["compilationObject"]
    assert consumer["output"] == expected_output
    assert consumer["assembly"] == "FibProgram"
    assert int(producer["process"]) > 0
    function = fields(one_prefix(lines, "DIRECT_FUNCTION "))
    assert function["process"] == producer["process"]
    assert function["route"] == "experimental-direct-pe"
    assert function["owner"] == expected_decl
    assert function["facade"] == "FibKt"
    assert function["method"] == "fib"
    assert function["methodRow"] == "1"
    assert function["paramCount"] == "1"
    assert function["returnType"] == "Int"
    assert function["flowCanCompleteNormally"] == "false"
    assert function["entryPoint"] == "false"
    assert int(function["instructionCount"]) >= 10
    pe = fields(one_prefix(lines, "DIRECT_PE "))
    assert pe["process"] == producer["process"]
    assert pe["route"] == "experimental-direct-pe"
    assert pe["direct"] == "true"
    assert pe["assembly"] == "FibProgram"
    assert pe["output"] == expected_output
    assert int(pe["bytes"]) > 512
    assert pe["types"] == "1" and pe["functions"] == "1" and pe["entryPointRow"] == "0"
    assert pe["birConstructed"] == "false" and pe["cirConstructed"] == "false"
    assert pe["serializedIr"] == "false"
    assert pe["bir2cirInvoked"] == "false" and pe["ilemitInvoked"] == "false"
    assert pe["legacyExecutableInvoked"] == "false"
    assert pe["mvid"] != ""
    assert one_prefix(lines, "OUTCOME ") == "OUTCOME route=experimental-direct-pe outcome=emitted errors=0"
    assert one_prefix(lines, "RESULT ") == "RESULT route=experimental-direct-pe bound=true consumed=true emitted=true diagnostics=0"
    assert out_entries == ["FibProgram.dll"], out_entries
    assert_no_bir_cir(case)
    dll = case / "out" / "FibProgram.dll"
    data = dll.read_bytes()
    assert data[:2] == b"MZ", "direct output is not a PE image"
    assert len(data) == int(pe["bytes"])
    return producer["process"], pe["mvid"], hashlib.sha256(data).hexdigest()


def main():
    if len(sys.argv) != 8:
        print("usage: verify_s3_direct.py <work> <fib> <add> <sum> <short> <negative> <compile-refs.txt>", file=sys.stderr)
        sys.exit(2)
    work = Path(sys.argv[1])
    fib = sys.argv[2]
    add = sys.argv[3]
    sum_sq = sys.argv[4]
    short = sys.argv[5]
    negative = sys.argv[6]
    refs_file = Path(sys.argv[7])
    refs_lines = [line for line in refs_file.read_text().splitlines() if line]
    assert len(refs_lines) == 170, f"expected 170 MSBuild-selected compile refs, found {len(refs_lines)}"

    # Default and S2-selected paths retain their behavior.
    rc, lines, cwd_entries, out_entries, case = load_case(work, "default-model")
    assert rc == 0 and cwd_entries == [] and out_entries == []
    expected_decl = parse_default_model(lines, fib)
    rc, lines, cwd_entries, out_entries, case = load_case(work, "default-bir")
    assert rc == 0 and cwd_entries == [], (rc, cwd_entries)
    parse_default_model(lines, fib)
    bir = case / "out" / "fib.bir.json"
    assert bir.is_file() and bir.stat().st_size > 0
    bir_text = bir.read_text()
    assert '"fileClass":"FibKt"' in bir_text and '"name":"fib"' in bir_text
    assert not list(case.rglob("*.cir.json"))
    rc, lines, cwd_entries, out_entries, case = load_case(work, "experimental-s2-fib")
    assert rc == 0 and cwd_entries == [] and out_entries == []
    assert_no_default_route(lines)
    assert find_prefix(lines, "SELECTION ") == ["SELECTION route=experimental-intake explicit=true"]
    assert not find_prefix(lines, "DIRECT_")
    assert one_prefix(lines, "RESULT ") == "RESULT route=experimental-intake bound=true consumed=true diagnostics=0"

    # Direct Fib emission: route/provenance, new PE, executable contract.
    p1, mvid1, hash1 = check_direct_fib(work, "direct-fib", fib, expected_decl)
    p2, mvid2, hash2 = check_direct_fib(work, "direct-fib-repeat", fib, expected_decl)
    assert p1 != p2, f"repeat direct run reused process id {p1} (transient provenance expected)"
    assert mvid1 != mvid2, "repeat direct run reused MVID (new PE expected)"
    assert hash1 != hash2, "repeat direct run produced identical bytes (cached/delegated output suspected)"

    inspect_text = (work / "direct-fib-inspect.log").read_text()
    assert "ASSEMBLY name=FibProgram version=0.0.0.0" in inspect_text
    assert "REFASM name=System.Runtime version=10.0.0.0" in inspect_text
    assert "METHOD type=FibKt name=fib sig=(System.Int32):System.Int32" in inspect_text
    run_text = (work / "direct-fib-run.log").read_text().strip()
    assert run_text == "RESULT=55 EXPECTED=55", run_text

    # Explicit selected failures: each keeps the route diagnostic and writes no PE/BIR/CIR.
    def check_unsupported(name, source, expected_kind, span):
        rc, lines, cwd_entries, out_entries, case = load_case(work, name)
        assert rc == 1, f"{name}: expected exit 1, got {rc}"
        assert cwd_entries == [] and out_entries == [], (name, cwd_entries, out_entries)
        assert_no_default_route(lines)
        selection = fields(one_prefix(lines, "SELECTION "))
        assert selection["route"] == "experimental-direct-pe" and selection["explicit"] == "true"
        producer = fields(one_prefix(lines, "PROVENANCE "))
        consumer = fields(one_prefix(lines, "DIRECT_CONSUMER "))
        assert consumer["process"] == producer["process"]
        assert consumer["compilationObject"] == producer["compilationObject"]
        unsupported = find_prefix(lines, "EXPERIMENTAL_UNSUPPORTED ")
        assert len(unsupported) == 1, unsupported
        parsed = fields(unsupported[0])
        assert parsed["kind"] == expected_kind, parsed
        if span is not None:
            assert parsed["span"] == span, parsed
        assert not find_prefix(lines, "DIRECT_FUNCTION ")
        assert not find_prefix(lines, "DIRECT_PE ")
        assert not find_prefix(lines, "OUTCOME route=experimental-direct-pe outcome=emitted")
        assert one_prefix(lines, "OUTCOME ") == "OUTCOME route=experimental-direct-pe outcome=explicit-failure errors=1"
        assert one_prefix(lines, "RESULT ") == "RESULT route=experimental-direct-pe bound=true consumed=false experimental_errors=1"
        assert_no_bir_cir(case)
        assert not list((case / "out").glob("*.dll")), f"{name}: failed selected route wrote a PE"

    check_unsupported("direct-unsupported-clr", add, "clr_call", "79:16")
    # SumSquares is now supported by the additive S4 array slice. Keep the S3
    # explicit-failure coverage on a genuinely unsupported multi-file input.
    check_unsupported("direct-unsupported-multifile", sum_sq, "multi_file", "-")
    check_unsupported("direct-unsupported-stdlib", short, "foreign_declarations", "-")

    for name, expected_message in (
        ("direct-incompatible", "--experimental-direct-pe cannot be combined with --emit-bir or --emit-bir-dir"),
        ("direct-incompatible-intake", "--experimental-intake and --experimental-direct-pe cannot be combined"),
    ):
        rc, lines, cwd_entries, out_entries, case = load_case(work, name)
        assert rc == 2, f"{name}: expected exit 2, got {rc}"
        assert cwd_entries == [] and out_entries == []
        joined = "\n".join(lines)
        assert expected_message in joined, joined
        for prefix in ("SELECTION ", "PROVENANCE ", "DIRECT_", "EXPERIMENTAL_", "OUTCOME "):
            assert not find_prefix(lines, prefix), f"{name}: incompatible selection entered route: {prefix}"
        assert_no_bir_cir(case)
        assert not list((case / "out").glob("*.dll"))

    rc, lines, cwd_entries, out_entries, case = load_case(work, "direct-incomplete")
    assert rc == 1 and cwd_entries == [] and out_entries == []
    assert find_prefix(lines, "SELECTION ")[0].startswith("SELECTION route=experimental-direct-pe explicit=true ")
    assert find_prefix(lines, "DIAGNOSTIC id=KSE0004 "), "missing KSE0004 diagnostic"
    assert "RESULT bound=false diagnostics=1" in lines
    assert_no_default_route(lines)
    assert not find_prefix(lines, "DIRECT_CONSUMER ")
    assert not find_prefix(lines, "DIRECT_FUNCTION ")
    assert not find_prefix(lines, "DIRECT_PE ")
    assert not list((case / "out").glob("*.dll"))


if __name__ == "__main__":
    main()
