#!/usr/bin/env python3
"""Exact-sort mutation guard: Bench-collections emitted IL must show the
exact sort arm's writeback guarded by a live-count check that throws
System.InvalidOperationException before the direct set_Item publishes
through a stale index, while the incumbent MutableCollectionsKt.sort
fallback is retained exactly once for the non-exact arm.

Green (candidate): `if (j >= ((ICollection<long>)objN).Count) { throw new
InvalidOperationException(); }` precedes the direct writeback assignment
`((IList<long>)objN)[j] = ...` in the same loop; incumbent sort fallback
retained.
Red (baseline): no InvalidOperationException throw anywhere in the file;
writeback publishes through set_Item unchecked (ArgumentOutOfRange on a
shrunk receiver).

Usage: assert-exact-sort-mutation-il.py <il-cs-file> <expect-green|expect-red>
Exit 0 iff expectation met. The candidate file is the ILSpy decompilation of
the Bench-collections assembly (CollectionsKt.cs); checks key on call/throw
shapes and relative order, not local numbering.
"""
import re
import sys
import pathlib

path = pathlib.Path(sys.argv[1])
mode = sys.argv[2]
t = path.read_text()

throw_check = re.search(
    r">=\s*\(\(ICollection<long>\)obj\d+\)\.Count\)\s*\{\s*throw new InvalidOperationException\(\);",
    t,
)
writeback_set = re.search(r"\(\(IList<long>\)obj\d+\)\[[^\]]+\]\s*=", t)
ordered = (
    throw_check is not None
    and writeback_set is not None
    and throw_check.start() < writeback_set.start()
)
checks = {
    "live-count throw check present": throw_check is not None,
    "throw check ordered before direct writeback set": ordered,
    "incumbent sort fallback retained": "MutableCollectionsKt.sort<long, long>(" in t,
}
green = all(checks.values())
for name, ok in checks.items():
    print(f"{'OK ' if ok else 'MISS'} {name}")
print(f"GUARD_GREEN={green} mode={mode}")
if mode == "expect-green":
    sys.exit(0 if green else 1)
elif mode == "expect-red":
    absent = "throw new InvalidOperationException" not in t
    print(f"MUTATION_GUARD_ABSENT={absent}")
    sys.exit(0 if absent and not green else 1)
else:
    sys.exit(2)
