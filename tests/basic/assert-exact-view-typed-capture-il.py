#!/usr/bin/env python3
"""Exact-view typed capture guard: Bench-collections emitted IL must show
the direct Add/indexer arms consuming typed capture slots with no operand
box before the direct call, while the fallback arms retain their boxed
calls (boxing deferred to the cold fallback conversion only).

Green (candidate): family-6 guard present; direct `Add(numN)` / direct
`((IList<long>)objN)[numN]` unboxed; no `.Add((long)obj` / `[(int)obj`
boxed-capture shapes; clrProjectedListAdd + starProjectionInvoke fallbacks
retained.
Red (baseline): the boxed-capture shapes are present.

Usage: assert-exact-view-typed-capture-il.py <il-cs-file> <expect-green|expect-red>
Exit 0 iff expectation met. The candidate file is the ILSpy decompilation of
the Bench-collections assembly (CollectionsKt.cs); BC/ILSpy variable names
may shift, so checks key on call shapes, not local numbering.
"""
import re
import sys
import pathlib

path = pathlib.Path(sys.argv[1])
mode = sys.argv[2]
t = path.read_text()

checks = {
    "family6 guard": "canUseExactMutableView" in t and "IList<long>" in t,
    "direct Add unboxed (no (long)obj cast)": ".Add((long)obj" not in t,
    "direct Add consumes typed slot": re.search(r"\.Add\(num\d+\)", t) is not None,
    "direct indexer unboxed (no [(int)obj] cast)": "[(int)obj" not in t,
    "direct indexer consumes typed slot": re.search(r"IList<long>\)obj\d+\)\[num\d+\]", t) is not None,
    "fallback clrProjectedListAdd retained": "clrProjectedListAdd" in t,
    "fallback starProjectionInvoke retained": "starProjectionInvoke" in t,
}
green = all(checks.values())
for name, ok in checks.items():
    print(f"{'OK ' if ok else 'MISS'} {name}")
print(f"GUARD_GREEN={green} mode={mode}")
if mode == "expect-green":
    sys.exit(0 if green else 1)
elif mode == "expect-red":
    boxed = ".Add((long)obj" in t or "[(int)obj" in t
    print(f"BOXED_CAPTURE_PRESENT={boxed}")
    sys.exit(0 if boxed and not green else 1)
else:
    sys.exit(2)
