#!/usr/bin/env python3
"""Exact-sort single-buffer guard (issue-46 Step 13): Bench-collections
emitted IL must show the natural exact-sort primitive arm allocating
exactly one sized typed scratch (`new long[` once), ping-ponging directly
between the list's own storage and that scratch (list-element typed
CompareTo(list-element) in the list-source pass, direct IList<long>
get/set in both merge directions, no same-index copy-in loop), with no
projected-array buffer helpers, while the incumbent
MutableCollectionsKt.sort fallback is retained exactly once for the
non-exact arm. The sortWith and non-primitive natural arms keep the
two-buffer object mechanism (Step 9/11/12) and are not claimed here.

Green (candidate): typed long[] buffers == 1, list-element
CompareTo(list-element) present, no same-index array=list copy-in, no
projected buffer accesses, incumbent sort fallback retained.
Red (Step 12 two-buffer baseline): typed long[] buffers == 2, compares
are array-element only, same-index copy-in present.

Usage: assert-exact-sort-single-buffer-il.py <il-cs-file> <expect-green|expect-red>
Exit 0 iff expectation met. The candidate file is the ILSpy decompilation
of the Bench-collections assembly (CollectionsKt.cs); checks key on
call/array shapes, not local numbering.
"""
import re
import sys
import pathlib

path = pathlib.Path(sys.argv[1])
mode = sys.argv[2]
t = path.read_text()

typed_buffers = len(re.findall(r"new long\[", t))
list_compare = re.search(
    r"\(\(IList<long>\)\w+\)\[\w+\]\.CompareTo\(\(\(IList<long>\)\w+\)\[\w+\]\)", t) is not None
copyin_same_index = re.search(
    r"\w+\[(\w+)\] = \(\(IList<long>\)\w+\)\[\1\];", t) is not None
projected_buffer_access = re.search(r"(read|write)ProjectedArray\(\(Array\)", t) is not None
checks = {
    "exactly one typed long[] sized scratch": typed_buffers == 1,
    "list-element typed CompareTo(list-element)": list_compare,
    "no same-index copy-in": not copyin_same_index,
    "no projected buffer accesses": not projected_buffer_access,
    "incumbent sort fallback retained": "MutableCollectionsKt.sort<long, long>(" in t,
}
green = all(checks.values())
for name, ok in checks.items():
    print(f"{'OK ' if ok else 'MISS'} {name}")
print(f"GUARD_GREEN={green} typed_long_buffers={typed_buffers} mode={mode}")
if mode == "expect-green":
    sys.exit(0 if green else 1)
elif mode == "expect-red":
    print(f"TWO_BUFFER_SHAPE={typed_buffers == 2 and not list_compare}")
    sys.exit(0 if typed_buffers == 2 and not list_compare and not green else 1)
else:
    sys.exit(2)
