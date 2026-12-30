#!/usr/bin/env python3
"""Step 56 verifier-only fix (candidate unchanged): first verifier pass
204/206 FAIL preserved in logs/first-failed-verify/; the inline ordering
check used find("CONTINUATION_REGISTERED ") on the whole log file and
matched the runner extra-prose header instead of the stdout event.
Search for the newline-anchored stdout line instead."""
WT = "/home/alex/sources/kolt-lang-worktrees/issue-104-105"
P = WT + "/.pdca/issue-104-105/rv1/step56/verify56.py"
h = open(P, encoding="utf-8").read()
old = '               out.find("CONTINUATION_REGISTERED "), out.find("HOST_YIELD_OBSERVED "),'
new = '               out.find("\\nCONTINUATION_REGISTERED "), out.find("HOST_YIELD_OBSERVED "),'
assert h.count(old) == 1, h.count(old)
h = h.replace(old, new)
open(P, "w", encoding="utf-8", newline="\n").write(h)
print("fix_verify56 OK")
