#!/usr/bin/env python3
"""Step-14 provenance assertions (issue-61 A-06): the credited compile-reference set
is the exact file SDK/MSBuild selected, and bound metadata declarations originate
from paths inside that selected set.

Modes:
  dump <dump-file> <producer> <target-ref> <private-stdlib> <runtime-twin>
      assert producer/target-ref/private-stdlib each occur exactly once as a line,
      runtime twin absent; print count + sha256 of the dump file bytes.
  model-source <adapter-log> <dump-file>
      assert every METADATA_FUNCTION sourcePath in the model log is a line of the
      dump file (metadata source == selected path), and at least one exists.
"""
import hashlib
import re
import sys
from pathlib import Path

FIELD_RE = re.compile(r'(?:^|\s)([A-Za-z_]+)=("([^"]*)"|(\S+))')


def fields(line):
    result = {}
    for match in FIELD_RE.finditer(line):
        result[match.group(1)] = match.group(3) if match.group(3) is not None else match.group(4)
    return result


def check_dump(argv):
    dump_path, producer, target_ref, private_stdlib, runtime_twin = argv
    data = Path(dump_path).read_bytes()
    lines = [line for line in data.decode().splitlines() if line]
    for name, want in (("producer", producer), ("target_ref", target_ref), ("private_stdlib", private_stdlib)):
        count = lines.count(want)
        assert count == 1, f"{name} occurs {count}x in selected set, expected exactly 1: {want}"
    assert runtime_twin not in lines, f"runtime twin unexpectedly selected: {runtime_twin}"
    print(f"dump_ok count={len(lines)} sha256={hashlib.sha256(data).hexdigest()} producer={producer}")


def check_model_source(argv):
    log_path, dump_path = argv
    selected = {line for line in Path(dump_path).read_text().splitlines() if line}
    sources = []
    for raw in Path(log_path).read_text().splitlines():
        if raw.startswith("METADATA_FUNCTION "):
            sources.append(fields(raw)["sourcePath"])
    assert sources, "no METADATA_FUNCTION sourcePath found in model log"
    for source in sources:
        assert source in selected, f"metadata source not in MSBuild-selected set: {source}"
    print(f"model_source_ok count={len(sources)} sources={sorted(set(sources))}")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "dump":
        check_dump(sys.argv[2:])
    elif mode == "model-source":
        check_model_source(sys.argv[2:])
    else:
        raise SystemExit(f"unknown mode: {mode}")
