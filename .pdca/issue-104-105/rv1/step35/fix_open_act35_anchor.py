import pathlib
P = pathlib.Path("/home/alex/sources/kolt-lang-worktrees/issue-104-105/.pdca/issue-104-105/rv1/step35/open_act_status35.py")
lines = P.read_text(encoding="utf-8").splitlines()
# lines 67-68 (1-based) are the redundant Git-state srep; drop both (anchor append already records attested pair)
assert lines[66].lstrip().startswith('srep("Freeze-'), lines[66][:80]
assert lines[67].lstrip().startswith('f"Freeze-'), lines[67][:80]
lines[66:68] = ["# Git-state attested-pair note already appended via the anchor replacement above."]
P.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("dropped redundant srep at lines 67-68")
