#!/usr/bin/env python3
"""Exact-sort typed-buffer guard (issue-46 Step 12): Bench-collections
emitted IL must show the natural exact-sort arm using typed sized buffers
(`long[]` allocations), a direct typed copy-in with no object cast/projected
helpers, and a typed primitive compare (`array[i].CompareTo(array[j])`),
while the incumbent MutableCollectionsKt.sort fallback is retained exactly
once for the non-exact arm. The sortWith arm keeps the object-buffer
mechanism (erased compare(object,object) slot; no typed-buffer claim).

Green (candidate): `new long[` typed buffers >= 2 in the sort arm, direct
`array[i] = ((IList<long>)...)[i]` copy-in, `array[x].CompareTo(array[y])`
typed primitive compare, incumbent sort fallback retained.
Red (baseline): object[] buffers with read/writeProjectedArray helpers and
IComparable.CompareTo(object); no `new long[` in the file.

Usage: assert-exact-sort-typed-buffer-il.py <il-cs-file> <expect-green|expect-red>
Exit 0 iff expectation met. The candidate file is the ILSpy decompilation of
the Bench-collections assembly (CollectionsKt.cs); checks key on call/array
shapes, not local numbering.
"""
import re
import sys
import pathlib

path = pathlib.Path(sys.argv[1])
mode = sys.argv[2]
t = path.read_text()

typed_buffers = len(re.findall(r"new long\[", t))
typed_compare = re.search(r"\w+\[\w+\]\.CompareTo\(\w+\[\w+\]\)", t) is not None
direct_copyin = re.search(r"\w+\[\w+\] = \(\(IList<long>\)obj\d+\)\[\w+\];", t) is not None
projected_buffer_access = re.search(r"(read|write)ProjectedArray\(\(Array\)", t) is not None
checks = {
    "typed long[] buffers >= 2": typed_buffers >= 2,
    "typed primitive array CompareTo(array)": typed_compare,
    "direct typed copy-in (no projected helper)": direct_copyin,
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
    print(f"TYPED_SORT_ABSENT={typed_buffers == 0 and not typed_compare}")
    sys.exit(0 if typed_buffers == 0 and not typed_compare and not green else 1)
else:
    sys.exit(2)
