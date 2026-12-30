import pathlib
p = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step35/run_step35.py")
t = p.read_text(encoding="utf-8")
lines = t.splitlines()
line = lines[749]
print(repr(line[-220:]))
# The intended structure mirrors pristine step34: fh.write("note: gc runs ...")
# as ONE string literal, then implicit concatenation with following literals.
# Currently line contains:  ... indices. "\n    "late runs ... Pending claim=0) "
# i.e. a closed string, backslash-n outside any string, then a new string.
# Replace the segment between the gc note start and 'late runs' with a clean
# single-string continuation: keep text, drop the stray closing/opening quotes.
old = 'is checked by indices. "' + chr(92) + 'n    "late runs'
new = 'is checked by indices. ' + chr(92) + 'n    late runs'
assert old in line, "old segment not found"
lines[749] = line.replace(old, new)
p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("fixed-note:", repr(lines[749][-160:]))
